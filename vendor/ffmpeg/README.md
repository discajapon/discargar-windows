# ffmpeg empaquetado

En Linux se usa el `ffmpeg` del sistema. En Windows no hay ninguna garantía
de que exista, así que el instalador incluye una build propia. El binario
**no se versiona en git** (`.gitignore` excluye `vendor/ffmpeg/bin/`): se
descarga aquí siguiendo estos pasos y el instalador lo recoge.

> Estado: **pendiente de completar en la fase de empaquetado.** Este archivo
> fija el procedimiento; los datos concretos (build, versión, URL, checksum)
> se rellenan al implementarla, verificándolos en la fuente oficial en ese
> momento — no se copian de memoria ni se inventan.

## Qué build usar

Requisitos, por orden de importancia:

1. **Código fuente publicado y accesible** para la versión exacta que se
   empaquete. La build activa componentes GPL de ffmpeg, así que la
   distribución obliga a acompañar (u ofrecer) ese código — ver `LICENSE` y
   la sección de licencias de este README raíz.
2. Build de 64 bits (x64). Otras arquitecturas quedan fuera de alcance.
3. Preferible una de las builds mantenidas pensando en yt-dlp, para
   compatibilidad de flags y post-procesado.

Candidatas a revisar en el momento de implementar (verificar en su web/repo
oficial, no asumir nada de aquí):

- Las builds enlazadas desde la documentación oficial de yt-dlp
  (`yt-dlp/FFmpeg-Builds`).
- Las builds "release essentials/full" de gyan.dev enlazadas desde
  <https://ffmpeg.org/download.html>.

## Qué anotar aquí al empaquetar

Rellenar esta tabla con datos reales:

| Campo | Valor |
|---|---|
| Proyecto de la build | _(p. ej. yt-dlp/FFmpeg-Builds)_ |
| Versión de ffmpeg | _(salida de `ffmpeg -version`)_ |
| Nombre del asset | _(nombre exacto del zip)_ |
| URL de descarga | _(enlace directo verificado)_ |
| SHA-256 del asset | _(checksum publicado y comprobado)_ |
| Código fuente correspondiente | _(URL al tarball/branch de esa versión)_ |
| Fecha de obtención | _(AAAA-MM-DD)_ |

## Colocación

Descomprimir y dejar `ffmpeg.exe` y `ffprobe.exe` en:

    vendor/ffmpeg/bin/

`discargar.paths.bundled_ffmpeg_dir()` los busca ahí en ejecución desde el
código fuente, y en `<carpeta del .exe>\ffmpeg\` cuando corre empaquetado
con PyInstaller. El instalador de Inno Setup copia ese `bin/` a esa carpeta.
