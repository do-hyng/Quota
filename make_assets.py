"""Draw the Windows icon and a preview with synthetic quotas only."""
import os
from pathlib import Path
import struct
import tempfile
import time

os.environ['QT_QPA_PLATFORM'] = 'windows'
os.environ['QT_ENABLE_HIGHDPI_SCALING'] = '0'
from PySide6.QtCore import QBuffer, QIODevice, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QApplication

import qt_widget as widget

ASSETS = Path(__file__).resolve().parent / 'assets'


def icon(size):
    image = QImage(size * 4, size * 4, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(size / 64, size / 64)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor('#122523'))
    painter.drawRoundedRect(QRectF(4, 4, 248, 248), 60, 60)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for start, color in [(44, '#50D5AE'), (164, '#FF9A70'), (284, '#8DB9FF')]:
        painter.setPen(QPen(QColor(color), 30, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(QRectF(49, 49, 148, 148), start * 16, 90 * 16)
    painter.setPen(QPen(QColor('#F4FAF8'), 28, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(146, 146), QPointF(201, 201))
    painter.end()
    out = QBuffer()
    out.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.scaled(size, size, Qt.AspectRatioMode.IgnoreAspectRatio,
                        Qt.TransformationMode.SmoothTransformation).save(out, 'PNG')
    return bytes(out.data())


def generate():
    app = QApplication([])
    ASSETS.mkdir(exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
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
        assert view.render_frame().save(str(ASSETS / 'preview.png'))
        view.close()
        app.processEvents()


if __name__ == '__main__':
    generate()
