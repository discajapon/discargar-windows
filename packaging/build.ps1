<#
    Construye discargar de principio a fin en Windows.

    Pasos:
      1. Crea/usa un venv en .venv-build e instala discargar + PyInstaller.
      2. Descarga y verifica ffmpeg (packaging\fetch-ffmpeg.ps1).
      3. Ejecuta PyInstaller (packaging\discargar.spec) -> dist\discargar\.
      4. Ejecuta Inno Setup (packaging\installer.iss)  -> installer\Output\.

    Requisitos previos en la máquina:
      - Python 3.11+ de 64 bits en el PATH.
      - Inno Setup 6 (ISCC.exe en el PATH, o pásalo con -Iscc "C:\ruta\ISCC.exe").

    Uso (desde la raíz del repo):
      powershell -ExecutionPolicy Bypass -File packaging\build.ps1
#>

param(
    [string]$Iscc = "ISCC.exe"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

Write-Host "== 1/4  venv + dependencias ==" -ForegroundColor Cyan
$venv = Join-Path $RepoRoot ".venv-build"
if (-not (Test-Path $venv)) { python -m venv $venv }
$py = Join-Path $venv "Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install .
& $py -m pip install pyinstaller

Write-Host "== 2/4  ffmpeg ==" -ForegroundColor Cyan
& $py -c "import sys" ; & powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "fetch-ffmpeg.ps1")

Write-Host "== 3/4  PyInstaller ==" -ForegroundColor Cyan
if (Test-Path (Join-Path $RepoRoot "build")) { Remove-Item -Recurse -Force (Join-Path $RepoRoot "build") }
if (Test-Path (Join-Path $RepoRoot "dist"))  { Remove-Item -Recurse -Force (Join-Path $RepoRoot "dist") }
& $py -m PyInstaller --noconfirm (Join-Path $PSScriptRoot "discargar.spec")

if (-not (Test-Path (Join-Path $RepoRoot "dist\discargar\discargar.exe"))) {
    throw "PyInstaller no produjo dist\discargar\discargar.exe"
}

Write-Host "== 4/4  Inno Setup ==" -ForegroundColor Cyan
& $Iscc (Join-Path $PSScriptRoot "installer.iss")

Write-Host ""
Write-Host "Hecho. Instalador en:" -ForegroundColor Green
Get-ChildItem (Join-Path $RepoRoot "installer\Output") | Format-Table Name, Length -AutoSize
