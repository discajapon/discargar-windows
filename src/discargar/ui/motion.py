"""Detección de "reducir movimiento" en Windows.

Equivalente de Windows al `ui/motion.py` de discargar-linux (que lee el
portal de escritorio de freedesktop). Expone **la misma interfaz pública**
—clase `ReducedMotion` con la propiedad `active` (bool) y la señal
`changed`— para que `Main.qml` y el resto de la UI común, sincronizada
desde el repo de Linux, no note la diferencia. Este archivo NO se
sincroniza: `sync-windows.yml` lo excluye expresamente.

En Windows la preferencia vive en:
    Configuración > Accesibilidad > Efectos visuales > Efectos de animación
y se consulta con SystemParametersInfo(SPI_GETCLIENTAREAANIMATION). Qt6
tiene `QStyleHints.reduceMotion`, pero esta versión de PySide6 no lo expone
(igual que en Linux), así que se lee por ctypes.

Windows avisa de los cambios con un broadcast WM_SETTINGCHANGE; capturarlo
exige un native event filter. Para mantener el código legible se opta por
un sondeo ligero con QTimer (una llamada barata cada 2 s): el ajuste se
cambia muy de vez en cuando y un retardo de segundos es imperceptible.
"""

from __future__ import annotations

import sys

from PySide6.QtCore import Property, QObject, QTimer, Signal

from discargar.log import get_logger

logger = get_logger(__name__)

_SPI_GETCLIENTAREAANIMATION = 0x1042
_POLL_INTERVAL_MS = 2000


def _animations_enabled() -> bool:
    """True si Windows tiene activadas las animaciones de interfaz. Ante
    cualquier fallo se asume que sí (comportamiento por defecto del SO)."""
    if sys.platform != "win32":
        return True
    import ctypes

    enabled = ctypes.c_int(1)
    ok = ctypes.windll.user32.SystemParametersInfoW(
        _SPI_GETCLIENTAREAANIMATION, 0, ctypes.byref(enabled), 0
    )
    if not ok:
        logger.warning("SystemParametersInfo(SPI_GETCLIENTAREAANIMATION) falló; se asumen animaciones activas")
        return True
    return bool(enabled.value)


class ReducedMotion(QObject):
    """`active` es True cuando el sistema pide reducir movimiento."""

    changed = Signal()

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._active = not _animations_enabled()

        if sys.platform == "win32":
            self._timer = QTimer(self)
            self._timer.setInterval(_POLL_INTERVAL_MS)
            self._timer.timeout.connect(self._poll)
            self._timer.start()
        else:
            logger.info("Fuera de Windows: 'reducir movimiento' queda desactivado")

    def _poll(self) -> None:
        active = not _animations_enabled()
        if active != self._active:
            self._active = active
            logger.info("Reducir movimiento: %s", active)
            self.changed.emit()

    def _get_active(self) -> bool:
        return self._active

    active = Property(bool, fget=_get_active, notify=changed)  # type: ignore[arg-type]
