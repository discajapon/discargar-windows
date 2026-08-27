"""Rutas del directorio de datos, configuración, estado y descargas del
usuario en Windows.

Equivalente a `paths.py` de discargar-linux (que usa la especificación XDG),
con la **misma interfaz pública** —`data_dir()`, `config_dir()`, `state_dir()`,
`engine_dir()`, `downloads_dir()`, `APP_NAME`— para que el motor común,
sincronizado desde el repo de Linux, funcione sin cambios. Este archivo
NO se sincroniza: es responsabilidad exclusiva de este repositorio.

Convenciones de Windows (ver README, sección "Directorio de datos"):

- Configuración editable por el usuario (`theme.toml`)  -> %APPDATA%
- Datos y caché: copia privada de yt-dlp, deno y ffmpeg -> %LOCALAPPDATA%
- Logs con el detalle técnico                           -> %LOCALAPPDATA%\\discargar\\logs
- Carpeta de descargas                                  -> API de Windows
  (SHGetKnownFolderPath / FOLDERID_Downloads), nunca una ruta fija.

Todas las rutas se derivan de variables de entorno y de la API del sistema,
así que soportan nombres de usuario con espacios o caracteres no ASCII sin
tratamiento especial: Python entrega esos valores ya como `str` Unicode.
"""

from __future__ import annotations

import ctypes
import os
import sys
from ctypes import wintypes
from pathlib import Path

APP_NAME = "discargar"


def _base_from_env(env_var: str, fallback_subdir: str) -> Path:
    """Base de %APPDATA% o %LOCALAPPDATA%, con respaldo bajo el perfil del
    usuario si la variable no estuviera definida (situación muy rara, pero
    barata de cubrir)."""
    value = os.environ.get(env_var)
    if value:
        return Path(value)
    return Path.home() / fallback_subdir


def config_dir() -> Path:
    """%APPDATA%\\discargar — archivo de tema editable por el usuario."""
    path = _base_from_env("APPDATA", "AppData/Roaming") / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def data_dir() -> Path:
    """%LOCALAPPDATA%\\discargar — copia privada de yt-dlp, deno y ffmpeg."""
    path = _base_from_env("LOCALAPPDATA", "AppData/Local") / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def state_dir() -> Path:
    """%LOCALAPPDATA%\\discargar\\logs — Windows no tiene un equivalente a
    XDG_STATE_HOME, así que los logs van bajo el directorio de datos local."""
    path = data_dir() / "logs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def engine_dir() -> Path:
    """Subdirectorio de datos donde viven yt-dlp.exe y deno.exe."""
    path = data_dir() / "engine"
    path.mkdir(parents=True, exist_ok=True)
    return path


# GUID de FOLDERID_Downloads: {374DE290-123F-4565-9164-39C4925E467B}
class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


_FOLDERID_DOWNLOADS = _GUID(
    0x374DE290,
    0x123F,
    0x4565,
    (ctypes.c_ubyte * 8)(0x91, 0x64, 0x39, 0xC4, 0x92, 0x5E, 0x46, 0x7B),
)


def _known_folder_downloads() -> Path | None:
    """Pregunta a Windows por la carpeta de descargas real del usuario.

    El usuario puede haberla movido (Propiedades > Ubicación), así que no
    vale asumir %USERPROFILE%\\Downloads. Devuelve None si la llamada falla,
    y el caller decide el respaldo.
    """
    if sys.platform != "win32":
        return None
    shell32 = ctypes.windll.shell32
    ole32 = ctypes.windll.ole32
    ptr = ctypes.c_wchar_p()
    # SHGetKnownFolderPath(rfid, dwFlags=0, hToken=NULL, ppszPath)
    result = shell32.SHGetKnownFolderPath(
        ctypes.byref(_FOLDERID_DOWNLOADS), 0, None, ctypes.byref(ptr)
    )
    try:
        if result != 0 or not ptr.value:
            return None
        return Path(ptr.value)
    finally:
        if ptr.value:
            ole32.CoTaskMemFree(ptr)


def downloads_dir() -> Path:
    """Carpeta de descargas del usuario.

    Primero la API de Windows; si no responde, %USERPROFILE%\\Downloads; y
    como último recurso ~/Downloads. Se crea si no existe.
    """
    path = _known_folder_downloads()
    if path is None:
        profile = os.environ.get("USERPROFILE")
        base = Path(profile) if profile else Path.home()
        path = base / "Downloads"
    path.mkdir(parents=True, exist_ok=True)
    return path


def bundled_ffmpeg_dir() -> Path | None:
    """Directorio con el ffmpeg/ffprobe empaquetados por el instalador, o
    None si no se encuentra (ejecución desde el código fuente sin haber
    colocado la build).

    En un build de PyInstaller (--onedir) los binarios se colocan en
    `<carpeta del .exe>\\ffmpeg\\`. En ejecución desde el repo se busca en
    `vendor/ffmpeg/bin/` en la raíz del proyecto. Consumido por el puente de
    ffmpeg del motor común; ver README, sección "ffmpeg empaquetado".
    """
    if getattr(sys, "frozen", False):
        candidate = Path(sys.executable).parent / "ffmpeg"
    else:
        candidate = Path(__file__).resolve().parents[2] / "vendor" / "ffmpeg" / "bin"
    exe = candidate / "ffmpeg.exe"
    return candidate if exe.is_file() else None
