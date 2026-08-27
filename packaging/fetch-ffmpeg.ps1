<#
    Descarga la build de ffmpeg empaquetada, verifica su SHA-256 y deja
    ffmpeg.exe, ffprobe.exe y sus DLL en vendor\ffmpeg\bin\.

    Los datos de la build están fijados abajo y documentados en
    vendor\ffmpeg\README.md. Para actualizar ffmpeg: cambia $Tag, $Zip y
    $Sha256 por los de la nueva release (verificando el checksum en el
    checksums.sha256 de esa release), y actualiza el README.

    Uso (desde la raíz del repo):  powershell -File packaging\fetch-ffmpeg.ps1
#>

$ErrorActionPreference = "Stop"

# --- Build fijada -----------------------------------------------------------
$Tag    = "autobuild-2026-08-26-14-58"
$Zip    = "ffmpeg-N-126277-ga8c7afa7d7-win64-gpl-shared.zip"
$Sha256 = "df22161a61472b59e58c8cc2baacab0be3158ed9401dd93de27e304402f848f2"
$Url    = "https://github.com/yt-dlp/FFmpeg-Builds/releases/download/$Tag/$Zip"
# Carpeta raíz dentro del zip (sin \bin):
$InnerDir = "ffmpeg-N-126277-ga8c7afa7d7-win64-gpl-shared"
# -------------------------------------------------------------------------

$RepoRoot = Split-Path -Parent $PSScriptRoot
$VendorBin = Join-Path $RepoRoot "vendor\ffmpeg\bin"
$Work = Join-Path $env:TEMP "discargar-ffmpeg"
$ZipPath = Join-Path $Work $Zip

New-Item -ItemType Directory -Force -Path $Work | Out-Null

Write-Host "Descargando $Zip ..."
Invoke-WebRequest -Uri $Url -OutFile $ZipPath

Write-Host "Verificando SHA-256 ..."
$actual = (Get-FileHash -Algorithm SHA256 -Path $ZipPath).Hash.ToLower()
if ($actual -ne $Sha256) {
    throw "Checksum no coincide.`n  esperado: $Sha256`n  obtenido: $actual"
}
Write-Host "  OK ($actual)"

Write-Host "Extrayendo ..."
$extractDir = Join-Path $Work "x"
if (Test-Path $extractDir) { Remove-Item -Recurse -Force $extractDir }
Expand-Archive -Path $ZipPath -DestinationPath $extractDir

$srcBin = Join-Path $extractDir "$InnerDir\bin"
if (-not (Test-Path (Join-Path $srcBin "ffmpeg.exe"))) {
    throw "No se encontró bin\ffmpeg.exe en el zip; ¿cambió la estructura? Revisa `$InnerDir."
}

if (Test-Path $VendorBin) { Remove-Item -Recurse -Force $VendorBin }
New-Item -ItemType Directory -Force -Path $VendorBin | Out-Null

# Se copia ffmpeg.exe, ffprobe.exe y todas las DLL; se descarta ffplay.exe
# (reproductor con GUI, ~18 MB, que discargar no usa).
Get-ChildItem -Path $srcBin -File |
    Where-Object { $_.Name -ne "ffplay.exe" } |
    Copy-Item -Destination $VendorBin

Write-Host ""
Write-Host "Listo. Contenido de vendor\ffmpeg\bin :"
Get-ChildItem $VendorBin | Format-Table Name, Length -AutoSize

& (Join-Path $VendorBin "ffmpeg.exe") -hide_banner -version | Select-Object -First 1
