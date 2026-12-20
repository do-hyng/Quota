"""Draw the Windows icon and a preview with synthetic quotas only."""
import os
from pathlib import Path
import struct
import tempfile
import time

os.environ['QT_QPA_PLATFORM'] = 'windows'
os.environ['QT_ENABLE_HIGHDPI_SCALING'] = '0'
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

import qt_widget as widget

ASSETS = Path(__file__).resolve().parent / 'assets'


def icon(size):
    renderer = QSvgRenderer(str(ASSETS / 'Quota.svg'))
    if not renderer.isValid():
        raise ValueError('Invalid Quota.svg')
    image = QImage(size * 5, size * 5, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    out = QBuffer()
    out.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.scaled(size, size, Qt.AspectRatioMode.IgnoreAspectRatio,
                        Qt.TransformationMode.SmoothTransformation).save(out, 'PNG')
    return bytes(out.data())


def generate():
    app = QApplication([])
    ASSETS.mkdir(exist_ok=True)
    sizes = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
    header = struct.pack('<HHH', 0, 1, len(sizes))
    data = b''
    for size in sizes:
        png = icon(size)
        header += struct.pack('<BBBBHHII', size % 256, size % 256, 0, 0, 1, 32,
                              len(png), 6 + 16 * len(sizes) + len(data))
        data += png
    (ASSETS / 'Quota.ico').write_bytes(header + data)
    with tempfile.TemporaryDirectory() as tmp:
        widget.SETTINGS = Path(tmp) / 'settings.json'
        widget.CACHE = Path(tmp) / 'cache.json'
        widget.credential_version = lambda: 0
        widget.gemini_credential_version = lambda: 0
        view = widget.Widget(start_timers=False)
        view.apply_size(160)
        for key, numbers in [('codex', (82, 68)), ('claude', (65, 91)), ('gemini', (94, 53))]:
            windows = {period: widget.WindowQuota(n, time.time() + 86400, '')
                       for period, n in zip(('5h', 'weekly'), numbers)}
            view.results[key] = widget.Usage(key, windows, time.time())
        for code in widget.LANGUAGES:
            view.apply_language(code)
            filename = 'preview.png' if code == 'en' else f'preview-{code}.png'
            if not view.render_frame().save(str(ASSETS / filename)):
                raise OSError(f'Could not write {filename}')
        view.close()
        app.processEvents()


if __name__ == '__main__':
    generate()
