# ffmpeg empaquetado

En Linux se usa el `ffmpeg` del sistema. En Windows no hay garantía de que
exista, así que el instalador incluye una build propia. Los binarios **no se
versionan en git** (`.gitignore` excluye `vendor/ffmpeg/bin/`): se obtienen
con `packaging\fetch-ffmpeg.ps1`, que descarga, **verifica el SHA-256** y
coloca los archivos en `vendor/ffmpeg/bin/`. El instalador de Inno Setup los
copia a `{app}\ffmpeg\`, donde `paths.bundled_ffmpeg_dir()` los localiza.

## Build fijada

| Campo | Valor |
|---|---|
| Proyecto de la build | [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds) (las builds que mantiene el proyecto yt-dlp) |
| Release | [`autobuild-2026-08-26-14-58`](https://github.com/yt-dlp/FFmpeg-Builds/releases/tag/autobuild-2026-08-26-14-58) |
| Asset | `ffmpeg-N-126277-ga8c7afa7d7-win64-gpl-shared.zip` |
| SHA-256 del asset | `df22161a61472b59e58c8cc2baacab0be3158ed9401dd93de27e304402f848f2` |
| Versión de ffmpeg | `N-126277-ga8c7afa7d7` (snapshot de la rama master, commit `a8c7afa7d7`) |
| Variante | `win64` · `gpl` · `shared` (ejecutables pequeños + DLLs comunes; total ~160 MB frente a ~290 MB de la estática) |
| Componentes GPL | Sí. El `LICENSE.txt` de la build es **GPL-3.0** (activa `--enable-gpl --enable-version3`) |
| Fecha de obtención | 2026-08-26 |

Checksums verificados también de los ejecutables extraídos (referencia, por
si hace falta comprobarlos tras extraer):

| Archivo | SHA-256 |
|---|---|
| `bin/ffmpeg.exe` | `e84dc5aaa5e7a4f9b7edab011e548fe488a60820c1eeda24fe8525fb135127ef` |
| `bin/ffprobe.exe` | `16de177278c4b476e711b2ff20c90d45118f38928e551404b1f4b2a04e871c5a` |

Se empaquetan `ffmpeg.exe`, `ffprobe.exe` y sus DLLs. Se descarta
`ffplay.exe` (reproductor con GUI que discargar no usa).

## Código fuente correspondiente (obligación de la GPL)

La build enlaza componentes GPL, así que hay que poder acompañar el código
fuente de **esa versión exacta**:

- **ffmpeg** en el commit `a8c7afa7d7`:
  <https://github.com/FFmpeg/FFmpeg/tree/a8c7afa7d7>
  (o `git clone https://github.com/FFmpeg/FFmpeg && git checkout a8c7afa7d7`).
  El repo oficial también está en <https://git.ffmpeg.org/ffmpeg.git>.
- **Recetas de compilación** (flags, dependencias, versión de cada
  biblioteca) usadas para producir este binario, fijadas en el mismo tag de
  la release:
  <https://github.com/yt-dlp/FFmpeg-Builds/tree/autobuild-2026-08-26-14-58>

El texto de licencia verbatim de la build está en
[`src/discargar/licenses/ffmpeg-build-LICENSE.txt`](../../src/discargar/licenses/ffmpeg-build-LICENSE.txt)
y es accesible desde **Ajustes > Licencias y créditos** en la propia app.

## Actualizar ffmpeg más adelante

1. Elige una release nueva en yt-dlp/FFmpeg-Builds (preferir un tag
   `autobuild-AAAA-MM-DD-HH-MM`, **no** el tag rodante `latest`, para poder
   fijar un checksum estable).
2. Coge el SHA-256 del asset `...-win64-gpl-shared.zip` de su
   `checksums.sha256`.
3. Actualiza `$Tag`, `$Zip`, `$Sha256` e `$InnerDir` en
   `packaging\fetch-ffmpeg.ps1`, y esta tabla.
4. Sustituye `ffmpeg-build-LICENSE.txt` por el `LICENSE.txt` de la nueva
   build (verbatim) si cambió.
5. Actualiza la sección de ffmpeg del README raíz.
