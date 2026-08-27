# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para discargar en Windows.

Modo **onedir** (una carpeta con el .exe y sus dependencias). Se eligió
frente a onefile porque onefile se autoextrae a un temporal en cada
arranque —cientos de MB con Qt— y eso retrasa visiblemente el primer
frame; onedir arranca en frío mucho antes, que es justo lo que pide el
criterio de aceptación 2 (ventana respondiendo desde el principio).

Construir desde la raíz del repo:  pyinstaller packaging\\discargar.spec
Salida:  dist\\discargar\\discargar.exe

ffmpeg NO lo mete este spec: lo añade el instalador de Inno Setup desde
vendor\\ffmpeg\\bin\\ (ver packaging\\installer.iss y vendor\\ffmpeg\\README.md).
Así el .exe de PyInstaller y el ffmpeg empaquetado se versionan y actualizan
por separado.
"""

import os

from PyInstaller.utils.hooks import collect_qt_qml_files

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
SRC = os.path.join(ROOT, "src")
PKG = os.path.join(SRC, "discargar")

# Recursos propios que la app abre en tiempo de ejecución con rutas relativas
# a discargar/__file__ (ver app.py: qml_dir = Path(__file__).parent/"ui"/"qml").
datas = [
    (os.path.join(PKG, "ui", "qml"), "discargar/ui/qml"),
    (os.path.join(PKG, "ui", "shaders"), "discargar/ui/shaders"),
    (os.path.join(PKG, "licenses"), "discargar/licenses"),
]

# Módulos QML de Qt (QtQuick, QtQuick.Window, ...) que Main.qml importa y que
# PyInstaller no descubre por análisis estático de Python.
datas += collect_qt_qml_files("PySide6")

hiddenimports = [
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtOpenGL",
    "PySide6.QtNetwork",
]

a = Analysis(
    [os.path.join(PKG, "app.py")],
    pathex=[SRC],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    excludes=[
        # Se descartan módulos grandes de Qt que discargar no usa, para
        # recortar el tamaño del instalador.
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtWebEngineQuick",
        "PySide6.Qt3DCore",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtMultimedia",
        "PySide6.QtPdf",
        "PySide6.QtDesigner",
        "tkinter",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="discargar",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,               # app de ventana: sin consola detrás
    disable_windowed_traceback=False,
    icon=os.path.join(SPECPATH, "discargar.ico"),
    version=os.path.join(SPECPATH, "version_info.txt"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="discargar",
)
