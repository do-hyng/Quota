"""Exercise the real Qt renderer and controls without account requests."""
from itertools import combinations
import os
from pathlib import Path
import tempfile
import time

from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication

import qt_widget as module


def verify_selection(widget, dialog, app):
    for size in (1, 2, 3):
        for selection in combinations(module.SERVICE_KEYS, size):
            boxes = dialog.service_switches
            for key in selection:
                if not boxes[key].isChecked():
                    boxes[key].click()
            for key, box in boxes.items():
                if key not in selection and box.isChecked():
                    box.click()
            app.processEvents()
            assert widget.services == selection
            assert module.read_local(module.SETTINGS)['services'] == list(selection)
            for key, box in boxes.items():
                assert box.isChecked() == (key in selection)
                assert box.hitButton(box.rect().center())
                assert box.width() >= box.sizeHint().width()
                assert box.isEnabled() == (len(selection) > 1 or key not in selection)
            if size == 1:
                boxes[selection[0]].click()
                assert widget.services == selection
            for percent in (80, 100, 120, 125, 160):
                widget.apply_size(percent)
                widget.render_frame()
                labels = {s for s, *_ in widget.text_regions}
                assert widget.height() == round((module.HEIGHT - (3 - size) * module.ROW_STEP) * widget.zoom)
                for key, _, name, _ in module.PROVIDERS:
                    assert (name in labels) == (key in selection)
                for row, key in enumerate(selection):
                    y = module.ROW_TOP + row * module.ROW_STEP + module.ROW_HEIGHT / 2
                    for column, period in enumerate(('5h', 'weekly')):
                        x = widget.quota_x(column) + module.QUOTA_WIDTH / 2
                        assert widget.button_at(x * widget.zoom, y * widget.zoom) == f'quota:{key}:{period}'
                buttons = []
                for name, x, y in widget.toolbar_buttons():
                    rect = widget.tool_rect(x, y)
                    assert rect.top() >= 0 and rect.bottom() <= widget.layout_height
                    assert rect.left() >= widget.content_width and rect.right() <= module.WIDTH
                    assert not any(rect.intersects(other) for other in buttons)
                    buttons.append(rect)
                    assert widget.button_at(x * widget.zoom, y * widget.zoom) == name


def verify_languages(widget, app):
    widget.settings_dialog = dialog = module.AppearanceDialog(widget)
    box = dialog.language_box
    dialog.setWindowOpacity(0)
    dialog.show()
    app.processEvents()
    switch = dialog.service_switches['claude']
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton, pos=QPoint(switch.width() - 15, switch.height() // 2))
    QTest.qWait(175)
    assert switch.position == 0 and 'claude' not in widget.services
    QTest.keyClick(switch, Qt.Key.Key_Space)
    QTest.qWait(175)
    assert switch.position == 1 and widget.services == module.SERVICE_KEYS
    assert widget.language == 'en' and box.count() == 10
    assert [box.itemData(i) for i in range(box.count())] == list(module.LANGUAGES)
    toolbars = {}
    for i, (code, strings) in enumerate(module.LANGUAGES.items()):
        box.setCurrentIndex(i)
        app.processEvents()
        assert widget.language == code and box.currentText() == strings.name
        assert all(label.text() == getattr(strings, key) for key, label in dialog.translated.items())
        verify_selection(widget, dialog, app)
        assert widget.tooltip_text('codex', '5h') == strings.waiting
        for result in widget.results.values():
            result.windows = {'5h': module.WindowQuota(99.7), 'weekly': module.WindowQuota(.4)}
        widget.results['gemini'].error = 'test'
        for percent in (80, 100, 120, 125, 160):
            widget.apply_size(percent)
            frame = widget.render_frame()
            balances = [(size, bold) for text, _, size, bold in widget.text_regions if text.endswith('%')]
            assert balances == [(13, True)] * 6, (code, percent, balances)
            assert {'>99%', '<1%'} <= {label for label, *_ in widget.text_regions}
            left = round(module.CONTENT_WIDTH * widget.zoom * frame.devicePixelRatio())
            toolbar = frame.copy(left, 0, frame.width() - left, frame.height())
            assert toolbar == toolbars.setdefault(percent, toolbar), (code, percent)
            labels = {s: (rect, size, bold) for s, rect, size, bold in widget.text_regions}
            assert labels[strings.five_hours][2] and labels[strings.weekly][2]
            for row, (key, nick, name, color) in enumerate(module.PROVIDERS):
                assert (nick in labels) == (code == 'ko')
                if code == 'ko':
                    assert labels[nick][1:] == (14, True) and labels[name][1:] == (9, False)
                else:
                    assert labels[name][1:] == (13, True)
                    center = module.ROW_TOP + row * module.ROW_STEP + module.ROW_HEIGHT / 2
                    assert labels[name][0].center().y() == center
                assert labels[name][0].right() < labels['!'][0].left(), (code, name, labels[name])
            assert labels['!'][0].right() <= module.QUOTA_LEFT
            assert labels[strings.five_hours][0].right() < labels[strings.weekly][0].left()
        for result in widget.results.values():
            result.windows.clear()
        assert module.read_local(module.SETTINGS)['language'] == code
        restored = module.Widget(start_timers=False)
        assert restored.language == code
        restored.close()
    box.setCurrentIndex(box.findData('ko'))
    assert widget.language == 'ko'
    for target, text in [('pin', '항상 위에 표시'), ('settings', '설정')]:
        widget.set_hover(target)
        widget.tooltip_timer.stop()
        widget.show_hover_tooltip()
        assert widget.tooltip_window.text() == text
        widget.set_hover(None)
    dialog.close()
    widget.settings_dialog = None


def verify():
    app = QApplication.instance() or QApplication([])
    # On Windows Qt's offscreen plugin can start with only a square placeholder font.
    if app.platformName() == 'offscreen' and not QFontDatabase.families():
        fonts = Path(os.environ['SystemRoot']) / 'Fonts'
        for face in ('malgun.ttf', 'malgunbd.ttf', 'segoeui.ttf', 'segoeuib.ttf',
                     'msyh.ttc', 'msjh.ttc', 'YuGothM.ttc'):
            QFontDatabase.addApplicationFont(str(fonts / face))
    temporary = tempfile.TemporaryDirectory(prefix='quota-qt-check-')
    module.SETTINGS = Path(temporary.name) / 'settings.json'
    module.CACHE = Path(temporary.name) / 'cache.json'
    widget = module.Widget(start_timers=False)
    widget.setWindowOpacity(0)
    widget.tooltip_window.setWindowOpacity(0)
    verify_languages(widget, app)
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
                    assert size == 13 and bold
            for name, x, y in widget.toolbar_buttons():
                assert widget.button_at(x * widget.zoom, y * widget.zoom) == name
                scale = widget.zoom * frame.devicePixelRatio()
                offsets = range(-round(6 * scale), round(6 * scale) + 1)
                colors = {frame.pixelColor(round(x * scale) + dx, round(y * scale) + dy).rgba()
                          for dx in offsets for dy in offsets}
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
                    hours = index * 2 + column
                    expected = f'1일 {hours}시간 뒤 초기화' if hours else '1일 뒤 초기화'
                    stamp = time.strftime('%Y-%m-%d %H:%M', time.localtime(reset_base + hours * 3600))
                    assert widget.tooltip_window.text() == expected + '\n' + stamp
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
        print('PASS: 10 languages, 7 service selections, 80/100/120/125/160% rendering, opaque non-overlapping tooltips at screen edges, pin and persistent settings.')
    finally:
        widget.close()
        app.processEvents()
        temporary.cleanup()


if __name__ == '__main__':
    verify()
