# Empaquetado de discargar para Windows

Todo esto **se ejecuta en Windows x64**. PyInstaller no hace cross-compile
desde Linux e Inno Setup es nativo de Windows.

## Sin máquina Windows: construir en CI

`.github/workflows/build-installer.yml` corre estos mismos pasos en un
runner `windows-latest` de GitHub y sube el instalador como artefacto.
Dispáralo desde **Actions > "Construir instalador de Windows" > Run
workflow**, o empujando un tag `vX.Y.Z` (que además lo adjunta a una
Release). El resto de este documento es para builds locales.

## Requisitos en la máquina de build

- Python 3.11 o más nuevo, de **64 bits**, en el `PATH`.
- [Inno Setup 6](https://jrsoftware.org/isinfo.php) — con `ISCC.exe` en el
  `PATH` (o se le pasa la ruta a `build.ps1` con `-Iscc`).
- Conexión a internet (para bajar PySide6, PyInstaller y la build de ffmpeg).

## Build completo

Desde la raíz del repo:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
```

Hace, en orden:

1. **venv** en `.venv-build\` + `pip install .` + `pip install pyinstaller`.
2. **ffmpeg**: `fetch-ffmpeg.ps1` descarga la build fijada, verifica su
   SHA-256 y deja los binarios en `vendor\ffmpeg\bin\`.
3. **PyInstaller**: `discargar.spec` (modo *onedir*) → `dist\discargar\`.
4. **Inno Setup**: `installer.iss` → `installer\Output\discargar-<versión>-setup.exe`.

## Archivos

| Archivo | Qué es |
|---|---|
| `discargar.spec` | Spec de PyInstaller. *onedir* (arranque en frío más rápido que *onefile*). Empaqueta QML, shaders y `licenses/`; **no** mete ffmpeg |
| `version_info.txt` | Recurso de versión de `discargar.exe` |
| `discargar.ico` / `discargar.svg` | Icono (multi-resolución) y su fuente |
| `fetch-ffmpeg.ps1` | Descarga + verificación + colocación de ffmpeg. Aquí se cambia la versión de ffmpeg al actualizar |
| `installer.iss` | Inno Setup: instalación por usuario (sin admin), menú de inicio, acceso directo opcional, desinstalador |
| `build.ps1` | Orquesta los cuatro pasos |

## Notas

- **Sin firma de código.** SmartScreen dirá "Editor desconocido"; el README
  raíz explica qué ve el usuario y por qué es seguro continuar.
- **onedir vs onefile**: *onedir* elegido porque *onefile* se autoextrae en
  cada arranque (cientos de MB de Qt) y retrasa el primer frame; el criterio
  de aceptación 2 pide la ventana respondiendo desde el principio.
- ffmpeg se instala en `{app}\ffmpeg\`. `paths.bundled_ffmpeg_dir()` lo
  localiza ahí cuando la app corre congelada.
- El desinstalador, al terminar, pregunta de forma explícita si borrar o
  conservar `%LOCALAPPDATA%\discargar` (tema, motor descargado, logs).
