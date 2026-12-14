"""Exercise the real Qt renderer and controls without account requests."""
from pathlib import Path
import tempfile
import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import qt_widget as module


def verify():
    module.gemini_credential_version = lambda: 0
    app = QApplication.instance() or QApplication([])
    temporary = tempfile.TemporaryDirectory(prefix='quota-qt-check-')
    module.SETTINGS = Path(temporary.name) / 'settings.json'
    module.CACHE = Path(temporary.name) / 'cache.json'
    module.credential_version = lambda: 0
    widget = module.Widget(start_timers=False)
    widget.setWindowOpacity(0)
    widget.tooltip_window.setWindowOpacity(0)
    reset_base = int(time.time()) + 86400 + 120
    for index, (key, *_) in enumerate(module.PROVIDERS):
        widget.results[key].error = ''
        widget.results[key].checked_at = time.time()
        for column, period in enumerate(('5h', 'weekly')):
            widget.results[key].windows[period] = module.WindowQuota(87 - index * 13 - column * 8,
                                                                  reset_base + (index * 2 + column) * 3600, '')
    try:
        for percent in (80, 100, 120, 125, 160):
            widget.apply_size(percent)
            app.processEvents()
            frame = widget.render_frame()
            assert widget.width() == round(module.WIDTH * percent / 100)
            assert widget.height() == round(module.HEIGHT * percent / 100)
            assert frame.pixelColor(0, 0).alpha() == 0
            assert frame.pixelColor(frame.width() // 2, frame.height() // 2).alpha() == 255
            corner = {frame.pixelColor(x, y).alpha() for x in range(round(12 * widget.zoom))
                      for y in range(round(12 * widget.zoom))}
            assert len([alpha for alpha in corner if 0 < alpha < 255]) >= 8, corner
            for label, bounds, size, bold in widget.text_regions:
                assert bounds.left() >= 0 and bounds.right() <= module.WIDTH, (label, bounds)
                assert bounds.top() >= 0 and bounds.bottom() <= module.HEIGHT, (label, bounds)
                if label in ('5시간', '주간'):
                    assert bold
                if label.endswith('%'):
                    assert size == 14
            for name, x, y, _ in widget.toolbar_buttons():
                assert widget.button_at(x * widget.zoom, y * widget.zoom) == name
                if name in ('refresh', 'close'):
                    colors = {frame.pixelColor(round(x * widget.zoom) + dx, round(y * widget.zoom) + dy).rgba()
                              for dx in range(-round(6 * widget.zoom), round(6 * widget.zoom) + 1)
                              for dy in range(-round(6 * widget.zoom), round(6 * widget.zoom) + 1)}
                    assert len(colors) >= 5, (name, colors)
            for index, (key, *_) in enumerate(module.PROVIDERS):
                assert widget.button_at(20 * widget.zoom, (module.ROW_TOP + index * module.ROW_STEP + 10) * widget.zoom) == 'drag'
                for column, period in enumerate(('5h', 'weekly')):
                    x = (module.QUOTA_LEFT + column * module.QUOTA_STEP + module.QUOTA_WIDTH / 2) * widget.zoom
                    y = (module.ROW_TOP + index * module.ROW_STEP + module.ROW_HEIGHT / 2) * widget.zoom
                    target = widget.button_at(x, y)
                    assert target == f'quota:{key}:{period}'
                    widget.set_hover(target)
                    widget.tooltip_timer.stop()
                    widget.show_tooltip(key, period)
                    assert widget.tooltip_window.text() == f'1일 {index * 2 + column}시간 뒤 초기화'
                    tooltip = widget.tooltip_window
                    assert not tooltip.frameGeometry().intersects(widget.frameGeometry())
                    assert widget.work_area().contains(tooltip.frameGeometry())
                    tooltip_frame = tooltip.grab().toImage()
                    assert tooltip_frame.pixelColor(0, 0).alpha() < 255
                    assert all(tooltip_frame.pixelColor(tx, ty).alpha() == 255
                               for tx in range(10, tooltip_frame.width() - 10)
                               for ty in range(6, tooltip_frame.height() - 6))
                    widget.set_hover(None)
                    assert not widget.tooltip_window.isVisible()
            if percent == 160:
                assert frame.save(str(Path(temporary.name) / 'render-check-160.png'))
        for screen in app.screens():
            area = screen.availableGeometry()
            for x in (area.left(), area.right() - widget.width() + 1):
                for y in (area.top(), area.bottom() - widget.height() + 1):
                    widget.move(x, y)
                    widget.set_hover('quota:gemini:weekly')
                    widget.tooltip_timer.stop()
                    widget.show_tooltip('gemini', 'weekly')
                    assert area.contains(widget.tooltip_window.frameGeometry())
                    assert not widget.tooltip_window.frameGeometry().intersects(widget.frameGeometry())
                    widget.set_hover(None)
        widget.results['codex'].windows['5h'] = module.WindowQuota()
        assert widget.tooltip_text('codex', '5h') == '별도 표시 없음'
        previous = widget.topmost
        widget.toggle_pin()
        assert widget.topmost != previous
        assert bool(widget.windowFlags() & Qt.WindowType.WindowStaysOnTopHint) == widget.topmost
        widget.toggle_pin()
        widget.hide()
        widget.settings_dialog = module.AppearanceDialog(widget)
        dialog = widget.settings_dialog
        dialog.opacity_slider.setValue(55)
        dialog.size_slider.setValue(125)
        assert abs(widget.windowOpacity() - .45) < .01
        saved = module.read_local(module.SETTINGS)
        assert saved['opacity'] == .45 and saved['zoom'] == 1.25
        second = module.AppearanceDialog(widget)
        assert second.opacity_slider.value() == 55 and second.size_slider.value() == 125
        second.close()
        dialog.reset_appearance()
        assert widget.zoom == 1 and widget.opacity == .93
        widget.save_settings()
        restored = module.Widget(start_timers=False)
        assert restored.zoom == 1 and restored.opacity == .93 and restored.topmost == widget.topmost
        restored.close()
        print('PASS: 80/100/120/125/160% rendering, opaque non-overlapping tooltips at screen edges, pin and persistent settings.')
    finally:
        widget.close()
        app.processEvents()
        temporary.cleanup()


if __name__ == '__main__':
    verify()
