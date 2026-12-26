# discargar (Windows)

Descarga vídeo y audio de la web pegando un enlace. Sin anuncios, sin
páginas intermedias, sin cuentas ni telemetría: todo el tráfico va directo
de tu conexión al servidor de origen. No hay backend propio.

Este es el repositorio de la versión **Windows**. La lógica común con la
versión de Linux (motor de descarga, interfaz, shaders) se mantiene
sincronizada automáticamente desde
[discargar-linux](https://github.com/discajapon/discargar-linux); ver
[Sincronización con discargar-linux](#sincronización-con-discargar-linux).

> **Estado del repositorio:** en construcción. Listo: la capa de plataforma
> (rutas de Windows, "reducir movimiento"), el lado receptor de la
> sincronización, y el empaquetado (spec de PyInstaller, script de Inno
> Setup, build de ffmpeg fijada y verificada — ver [`packaging/`](packaging/)),
> incluido un workflow que construye el instalador en CI
> ([`build-installer.yml`](.github/workflows/build-installer.yml)).
> Pendiente: lanzar ese build y probar el instalador resultante en una
> Windows limpia.

## Cómo funciona

El motor de descarga es [yt-dlp](https://github.com/yt-dlp/yt-dlp)
discargar gestiona su propia copia privada en tu directorio de datos de
usuario (no usa ni modifica ningún yt-dlp que tuvieras en el sistema), la
mantiene actualizada sola, y la invoca para descargar siempre a la mejor
calidad disponible, fusionando vídeo y audio con `ffmpeg` en un `.mp4` que
se guarda en tu carpeta de descargas. Desde la versión 2025.11.12 yt-dlp
necesita además un runtime de JavaScript externo para YouTube; discargar
gestiona igual de forma privada una copia de
[deno](https://github.com/denoland/deno) para eso.

A diferencia de Linux, **ffmpeg va incluido en el instalador**: en Windows
no hay un gestor de paquetes del sistema del que obtenerlo de forma fiable.
Ver [ffmpeg empaquetado](#ffmpeg-empaquetado).

## Instalación

> Pendiente: el instalador (`discargar-<versión>-setup.exe`) todavía no se
> publica (falta construirlo en Windows; ver [`packaging/README.md`](packaging/README.md)).
> Esta sección describe qué verás al ejecutarlo.

- Instalación **por usuario**, sin privilegios de administrador: no aparece
  el aviso de Control de cuentas de usuario (UAC).
- Crea la entrada "Discargar" en el menú de inicio con su icono, y ofrece
  (opcional) un acceso directo en el escritorio.
- Queda registrado en **Configuración > Aplicaciones > Aplicaciones
  instaladas**, con su propio desinstalador.

### "Editor no reconocido" / Windows SmartScreen

El ejecutable **no está firmado digitalmente** (es una decisión tomada, no
un descuido: la firma cuesta dinero y no aporta a un proyecto de
aprendizaje). La primera vez que lo abras, Windows SmartScreen mostrará una
pantalla azul del tipo:

> **Windows protegió tu PC**
> Microsoft Defender SmartScreen impidió el inicio de una aplicación no
> reconocida. Editor: Desconocido.

Es lo normal para cualquier programa sin firma, no significa que haya nada
malicioso. Para continuar: pulsa **Más información** y luego **Ejecutar de
todas formas**. Si prefieres no fiarte de la palabra de este README, el
código es público y el instalador solo escribe en tu carpeta de usuario.

### Windows Defender (antivirus)

> Pendiente de verificar en una Windows limpia con Defender activo. Si la
> descarga o la ejecución de yt-dlp / deno / ffmpeg desde el directorio de
> datos disparara una detección, aquí se documentará la exclusión concreta
> que tendrías que añadir tú manualmente (Seguridad de Windows > Protección
> antivirus > Exclusiones). La app **nunca** toca la configuración de
> Defender por su cuenta.

## Directorio de datos

discargar sigue las convenciones de Windows y no toca nada del sistema:

| Contenido | Ubicación |
|---|---|
| Tema editable (`theme.toml`) | `%APPDATA%\discargar\` |
| Copia privada de yt-dlp y deno (se descargan al primer uso) | `%LOCALAPPDATA%\discargar\engine\` |
| Logs con el detalle técnico | `%LOCALAPPDATA%\discargar\logs\` |
| ffmpeg (va en el instalador, no se descarga) | `<carpeta de instalación>\ffmpeg\` |
| Descargas | tu carpeta de **Descargas**, consultada a Windows
  (`SHGetKnownFolderPath`), respetando que la hayas movido de sitio |

Las rutas funcionan con nombres de usuario que tengan espacios o caracteres
no ASCII.

## Editar el tema

Todo el aspecto visual (colores del degradado, opacidad y refracción del
cristal, tipografía, duración de las transiciones, etc.) vive en un archivo
de texto legible:

```
%APPDATA%\discargar\theme.toml
```

Se crea con valores por defecto en el primer arranque. Edítalo con la app
abierta: los cambios se aplican al momento, sin reiniciar. Un valor
inválido o fuera de rango se ignora (queda anotado en el log) y se usa el
valor por defecto de esa clave concreta, sin afectar al resto del archivo.

Ahí mismo se elige el canal de actualización del motor
(`[engine] channel = "nightly"` o `"stable"`).

## ffmpeg empaquetado

El instalador incluye una build de ffmpeg (en Windows no hay un gestor de
paquetes del sistema del que obtenerla de forma fiable):

| | |
|---|---|
| Build | [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds), release `autobuild-2026-08-26-14-58` |
| Asset | `ffmpeg-N-126277-ga8c7afa7d7-win64-gpl-shared.zip` (SHA-256 `df22161a…f848f2`) |
| Versión de ffmpeg | `N-126277-ga8c7afa7d7` (rama master, commit `a8c7afa7d7`) |

Esa build **activa componentes bajo GPL** (su `LICENSE.txt` es GPL-3.0). Por
eso:

- `LICENSE` (GPL-3.0-or-later) cubre discargar; el **código fuente
  correspondiente a esa versión exacta** de ffmpeg —y las recetas de
  compilación— se enlazan en
  [`vendor/ffmpeg/README.md`](vendor/ffmpeg/README.md) y el texto de licencia
  verbatim está en `src/discargar/licenses/ffmpeg-build-LICENSE.txt`,
  accesible desde **Ajustes > Licencias y créditos** en la app.
- Los créditos a yt-dlp, ffmpeg y deno son visibles en esa misma pantalla.
  Con ffmpeg empaquetado, el crédito a ffmpeg es obligatorio.

Los binarios no se versionan en git: `packaging\fetch-ffmpeg.ps1` los
descarga y verifica el SHA-256 antes de construir el instalador. Para
actualizar ffmpeg, ver `vendor/ffmpeg/README.md`.

## Uso responsable

Descarga solo contenido que sea tuyo, que tenga una licencia libre, o que su
titular permita copiar. discargar es una herramienta; el uso que le des es
tu responsabilidad.

## Sincronización con discargar-linux

La lógica que comparten las dos plataformas se escribe **una sola vez**, en
[discargar-linux](https://github.com/discajapon/discargar-linux), y llega
aquí mediante un workflow
([`sync-windows.yml`](https://github.com/discajapon/discargar-linux/blob/main/.github/workflows/sync-windows.yml)
en aquel repo) que abre un *pull request* en este —nunca empuja directo a
`main`— cada vez que allí cambia algo en:

- `src/discargar/engine/` — motor completo (instalación/actualización de
  yt-dlp y deno, invocación de descargas, progreso, errores).
- `src/discargar/ui/` — interfaz, **excepto** `ui/motion.py`.
- `src/discargar/app.py` y `src/discargar/log.py`.

### Responsabilidad exclusiva de este repositorio

Lo específico de Windows no lo toca la sincronización nunca (y el workflow
[`guard-sync.yml`](.github/workflows/guard-sync.yml) marca en rojo un PR de
sync que se salga de `engine/` + `ui/`):

- `src/discargar/paths.py` — rutas de Windows (`%APPDATA%`,
  `%LOCALAPPDATA%`, carpeta de Descargas vía API), con la misma interfaz
  pública que la versión XDG de Linux.
- `src/discargar/ui/motion.py` — "reducir movimiento" leído de
  `SystemParametersInfo` en vez del portal de escritorio de Linux; misma
  interfaz pública (`ReducedMotion.active`).
- `src/discargar/licenses/` — incluye la licencia y el enlace al código
  fuente de la build de ffmpeg empaquetada.
- `pyproject.toml`, `packaging/`, `installer/`, `vendor/`, `.github/`,
  este `README.md` y `LICENSE`.

### Puesta en marcha (en discargar-linux)

Para que el workflow funcione hacen falta, en la configuración de
**discargar-linux** (Settings > Secrets and variables > Actions):

- Variable `WINDOWS_REPO` = `discajapon/discargar-windows`.
- Secreto `WINDOWS_REPO_TOKEN` = un token (fine-grained PAT) con permiso de
  escritura de *Contents* y *Pull requests* sobre este repositorio. Debe
  ser el mismo que ya se haya configurado allí, no uno nuevo.

Mientras no estén configurados, el workflow no hace nada (falla su propia
comprobación inicial con un mensaje claro, no se queda a medias).

## Licencia

GPL-3.0-or-later. Ver [LICENSE](LICENSE). Créditos y licencias de terceros
(PySide6/Qt, yt-dlp, deno, ffmpeg) accesibles desde los ajustes de la
propia app y en [`src/discargar/licenses/`](src/discargar/licenses/).
discajapon.com
.

