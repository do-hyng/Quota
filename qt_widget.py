"""Antialiased desktop quota widget; existing account data and settings stay local."""
from __future__ import annotations

import ctypes
import json
import math
import msvcrt
from pathlib import Path
import queue
import sys
import threading
import time

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QImage, QKeySequence, QPainter, QPainterPath, QPen, QPolygonF, QShortcut
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QHBoxLayout, QLabel, QMenu, QPushButton, QSlider, QVBoxLayout, QWidget

from usage_sources import BASE, POLL_SECONDS, Usage, WindowQuota, fetch_all, gemini_credential_version
from claude_auth import credential_version
from widget_languages import LANGUAGES, language_code, reset_label

BG, CARD, TEXT = '#FFFFFF', '#F4F7F6', '#24332F'
MUTED, DIM, TRACK = '#5C6D67', '#798981', '#DEE6E2'
PROVIDERS = [('codex', '짚', 'Codex', '#1E9B7B'),
             ('claude', '클', 'Claude', '#D97757'),
             ('gemini', '젬', 'Antigravity', '#8AB4F8')]
CONTENT_WIDTH = 246
WIDTH, HEIGHT = 280, 115
ROW_TOP, ROW_STEP, ROW_HEIGHT = 23, 29, 25
QUOTA_LEFT, QUOTA_STEP, QUOTA_WIDTH = 96, 80, 50
RENDER_SCALE = 3
SETTINGS, CACHE = BASE / 'widget-settings.json', BASE / 'usage-cache.json'
FOCUS, CLOSE = BASE / 'show.request', BASE / 'close.request'


def read_local(path):
    try:
        result = json.loads(path.read_text(encoding='utf-8'))
        return result if isinstance(result, dict) else {}
    except (OSError, ValueError):
        return {}


def save_local(path, data):
    try:
        temporary = path.with_suffix('.tmp')
        temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        temporary.replace(path)
    except OSError:
        pass


def stamp(path):
    try:
        return path.stat().st_mtime_ns
    except OSError:
        return 0


def bounded(value, default, lower, upper):
    return max(lower, min(upper, value)) if isinstance(value, (int, float)) and math.isfinite(value) else default


def try_lock(path):
    handle = path.open('a+b')
    if handle.seek(0, 2) == 0:
        handle.write(b'0')
        handle.flush()
    handle.seek(0)
    try:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        handle.close()
        return None
    return handle


def single_instance(restart=False):
    path = BASE / 'widget.lock'
    lock = try_lock(path)
    if lock is not None:
        return lock
    if not restart:
        FOCUS.touch()
        return None

    # The old widget saves its settings and finishes any login refresh before unlocking.
    CLOSE.touch()
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        time.sleep(.05)
        lock = try_lock(path)
        if lock is not None:
            return lock
    return None


def interface_font(language, points=10):
    family = {'ko': 'Malgun Gothic', 'ja': 'Yu Gothic UI', 'zh-CN': 'Microsoft YaHei UI',
              'zh-TW': 'Microsoft JhengHei UI'}.get(language, 'Segoe UI')
    return QFont(family, points)


class ResetTooltip(QLabel):
    def __init__(self, parent):
        super().__init__(parent, Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.NoDropShadowWindowHint | Qt.WindowType.WindowTransparentForInput)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFont(interface_font(parent.language))
        self.setContentsMargins(9, 6, 9, 6)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def paintEvent(self, event):
        # A translucent top-level QLabel can skip its stylesheet background.
        # Paint the opaque body explicitly; only its rounded corners are clear.
        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(BG))
        painter.drawRoundedRect(QRectF(self.rect()), 6, 6)
        painter.setPen(QColor(TEXT))
        painter.setFont(self.font())
        painter.drawText(self.contentsRect(), Qt.AlignmentFlag.AlignCenter, self.text())
        painter.end()


class LanguageBox(QComboBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(MUTED), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                            Qt.PenJoinStyle.RoundJoin))
        painter.translate(self.width() - 14, self.height() / 2)
        painter.drawPolyline(QPolygonF([QPointF(-4, -2), QPointF(0, 2), QPointF(4, -2)]))
        painter.end()


class AppearanceDialog(QDialog):
    def __init__(self, owner):
        super().__init__(owner, Qt.WindowType.Tool)
        self.owner = owner
        self.translated = {}
        self.setStyleSheet('QDialog { background: white; } QLabel { color: #24332F; } '
                           'QComboBox { background: #F4F7F6; color: #24332F; padding: 5px 8px; border: 1px solid #DEE6E2; border-radius: 5px; } '
                           'QComboBox::drop-down { border: none; width: 24px; } '
                           'QComboBox::down-arrow { image: none; } '
                           'QComboBox:focus { border-color: #1E9B7B; } '
                           'QComboBox QAbstractItemView { background: white; color: #24332F; selection-background-color: #1E9B7B; selection-color: white; } '
                           'QPushButton { background: #F4F7F6; color: #24332F; border: none; border-radius: 5px; padding: 7px 12px; } '
                           'QPushButton:hover { background: #DEE6E2; } '
                           'QSlider::groove:horizontal { height: 5px; background: #DEE6E2; border-radius: 2px; } '
                           'QSlider::sub-page:horizontal { background: #1E9B7B; border-radius: 2px; } '
                           'QSlider::handle:horizontal { width: 13px; margin: -4px 0; background: #1E9B7B; border-radius: 6px; }')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        languages = QHBoxLayout()
        language_label = self.label('language', bold=True)
        languages.addWidget(language_label)
        languages.addStretch()
        self.language_box = LanguageBox()
        self.language_box.setMinimumWidth(168)
        for code, strings in LANGUAGES.items():
            self.language_box.addItem(strings.name, code)
            self.language_box.setItemData(self.language_box.count() - 1, interface_font(code), Qt.ItemDataRole.FontRole)
        self.language_box.setCurrentIndex(self.language_box.findData(owner.language))
        self.language_box.currentIndexChanged.connect(self.select_language)
        language_label.setBuddy(self.language_box)
        languages.addWidget(self.language_box)
        layout.addLayout(languages)
        self.size_slider, self.size_value = self.add_slider(
            layout, 'size', 80, 160, round(owner.zoom * 100), 'smaller', 'larger')
        layout.addSpacing(4)
        self.opacity_slider, self.opacity_value = self.add_slider(
            layout, 'transparency', 0, 80, round((1 - owner.opacity) * 100), 'opaque', 'transparent')
        buttons = QHBoxLayout()
        reset = self.translated['defaults'] = QPushButton()
        reset.clicked.connect(self.reset_appearance)
        close = self.translated['close'] = QPushButton()
        close.clicked.connect(self.close)
        buttons.addWidget(reset)
        buttons.addStretch()
        buttons.addWidget(close)
        layout.addSpacing(5)
        layout.addLayout(buttons)
        self.size_slider.valueChanged.connect(owner.apply_size)
        self.opacity_slider.valueChanged.connect(owner.apply_transparency)
        self.retranslate()

    def select_language(self, index):
        self.owner.apply_language(self.language_box.itemData(index))

    def retranslate(self):
        strings = self.owner.strings
        self.language_box.setCurrentIndex(self.language_box.findData(self.owner.language))
        self.setWindowTitle('Quota · ' + strings.settings)
        self.setFont(interface_font(self.owner.language))
        for key, control in self.translated.items():
            control.setText(getattr(strings, key))
        self.language_box.setAccessibleName(strings.language)
        self.size_slider.setAccessibleName(strings.size)
        self.opacity_slider.setAccessibleName(strings.transparency)
        self.layout().invalidate()
        hint = self.sizeHint()
        self.setFixedSize(max(310, hint.width()), hint.height())

    def label(self, key, bold=False):
        label = self.translated[key] = QLabel()
        if bold:
            label.setStyleSheet('font-weight: bold;')
        return label

    def add_slider(self, layout, title, lower, upper, value, left, right):
        heading = QHBoxLayout()
        title_label = self.label(title, bold=True)
        value_label = QLabel(f'{value}%')
        heading.addWidget(title_label)
        heading.addStretch()
        heading.addWidget(value_label)
        layout.addLayout(heading)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(lower, upper)
        slider.setValue(value)
        slider.setMinimumHeight(22)
        slider.valueChanged.connect(lambda current: value_label.setText(f'{current}%'))
        layout.addWidget(slider)
        hints = QHBoxLayout()
        hints.addWidget(self.label(left))
        hints.addStretch()
        hints.addWidget(self.label(right))
        layout.addLayout(hints)
        return slider, value_label

    def reset_appearance(self):
        self.size_slider.setValue(100)
        self.opacity_slider.setValue(7)


class Widget(QWidget):
    def __init__(self, start_timers=True):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.NoDropShadowWindowHint)
        self.live_run = start_timers
        self.settings = read_local(SETTINGS)
        self.topmost = bool(self.settings.get('topmost', False))
        self.opacity = bounded(self.settings.get('opacity'), .93, .2, 1.0)
        self.zoom = bounded(self.settings.get('zoom'), 1.0, .8, 1.6)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.topmost)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowOpacity(self.opacity)
        self.language = language_code(self.settings.get('language'))
        self.setWindowTitle(self.widget_title())
        self.setMouseTracking(True)
        self.setFixedSize(round(WIDTH * self.zoom), round(HEIGHT * self.zoom))
        self.results = {key: Usage(key) for key, *_ in PROVIDERS}
        self.events = queue.Queue()
        self.pending = set()
        self.refreshing = False
        self.last_attempt = {key: 0.0 for key in self.results}
        self.next_refresh = {key: 0.0 for key in self.results}
        self.next_allowed = {key: 0.0 for key in self.results}
        self.failures = {key: 0 for key in self.results}
        self.claude_auth_stamp = credential_version()
        self.gemini_auth_stamp = gemini_credential_version()
        self.next_gemini_check = time.monotonic() + 10
        self.workers = []
        self.focus_stamp, self.close_stamp = stamp(FOCUS), stamp(CLOSE)
        self.hover = None
        self.drag_origin = None
        self.settings_dialog = None
        self.tooltip_window = ResetTooltip(self)
        self.tooltip_timer = QTimer(self)
        self.tooltip_timer.setSingleShot(True)
        self.tooltip_timer.timeout.connect(self.show_hover_tooltip)
        self.frame_image = None
        self.frame_signature = None
        self.text_regions = []
        self.load_cache()
        screen = QApplication.primaryScreen()
        x, y = self.settings.get('x'), self.settings.get('y')
        if isinstance(x, int) and isinstance(y, int):
            screen = QApplication.screenAt(QPoint(x, y)) or screen
        area = screen.availableGeometry()
        x = x if isinstance(x, int) else area.right() - self.width() - 22
        y = y if isinstance(y, int) else area.top() + 42
        self.move(max(area.left(), min(x, area.right() - self.width() + 1)),
                  max(area.top(), min(y, area.bottom() - self.height() + 1)))
        QShortcut(QKeySequence('F5'), self, activated=self.refresh)
        QShortcut(QKeySequence('Alt+F4'), self, activated=self.close)
        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(250)
        self.poll_timer.timeout.connect(self.tick)
        self.last_frame_tick = 0
        self.last_tooltip_tick = 0
        if start_timers:
            self.poll_timer.start()
            QTimer.singleShot(120, lambda: self.refresh(automatic=True))

    @property
    def strings(self):
        return LANGUAGES[self.language]

    def widget_title(self):
        return 'Quota — 짚 · 클 · 젬' if self.language == 'ko' else 'Quota'

    def apply_language(self, code):
        code = language_code(code)
        if code == self.language:
            return
        self.hide_tooltip()
        self.hover = None
        self.language = code
        self.setWindowTitle(self.widget_title())
        self.tooltip_window.setFont(interface_font(code))
        if self.settings_dialog is not None:
            self.settings_dialog.retranslate()
        self.invalidate()
        self.save_settings()

    def work_area(self):
        screen = QApplication.screenAt(self.frameGeometry().center()) or QApplication.primaryScreen()
        return screen.availableGeometry()

    def showEvent(self, event):
        super().showEvent(event)
        if sys.platform == 'win32':
            from ctypes import wintypes
            set_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
            set_attribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
            set_attribute.restype = ctypes.c_long
            no_border = wintypes.DWORD(0xFFFFFFFE)  # DWMWA_COLOR_NONE
            set_attribute(int(self.winId()), 34, ctypes.byref(no_border), ctypes.sizeof(no_border))

    def load_cache(self):
        for key, value in read_local(CACHE).items():
            if key not in self.results or not isinstance(value, dict):
                continue
            try:
                windows = {period: WindowQuota(**quota) for period, quota in value['windows'].items()
                           if period in ('5h', 'weekly')}
                checked = float(value['checked_at'])
                for quota in windows.values():
                    if quota.remaining is not None and (not math.isfinite(quota.remaining) or not 0 <= quota.remaining <= 100):
                        raise ValueError('Invalid cached quota')
                self.results[key] = Usage(key, windows, checked, value.get('error', ''))
                self.last_attempt[key] = bounded(value.get('last_attempt'), 0, 0, float('inf'))
                self.next_allowed[key] = bounded(value.get('next_allowed'), 0, 0, float('inf'))
                self.next_refresh[key] = bounded(value.get('next_refresh'), checked + POLL_SECONDS, 0, float('inf'))
                self.failures[key] = int(bounded(value.get('failures'), 0, 0, 10))
                version = value.get('credential_version', 0)
                if ((key == 'claude' and version and version != self.claude_auth_stamp) or
                        (key == 'gemini' and (version != self.gemini_auth_stamp or (not version and checked)))):
                    self.last_attempt[key] = self.next_allowed[key] = self.next_refresh[key] = 0
                    self.failures[key] = 0
                    self.results[key] = Usage(key, error='로그인 갱신 · 조회 대기')
            except (KeyError, TypeError, ValueError):
                continue

    def save_cache(self):
        versions = {'claude': self.claude_auth_stamp, 'gemini': self.gemini_auth_stamp or 0}
        save_local(CACHE, {key: {'windows': {p: vars(q) for p, q in item.windows.items()},
                                'checked_at': item.checked_at, 'error': item.error,
                                'last_attempt': self.last_attempt[key], 'next_allowed': self.next_allowed[key],
                                'next_refresh': self.next_refresh[key], 'failures': self.failures[key],
                                'credential_version': versions.get(key, 0)}
                           for key, item in self.results.items() if item.checked_at or item.error})

    @staticmethod
    def toolbar_buttons():
        center = CONTENT_WIDTH + (WIDTH - CONTENT_WIDTH) / 2
        return [('refresh', center, 18), ('pin', center, 45),
                ('settings', center, 72), ('close', center, 99)]

    def text(self, painter, x, y, text, size=11, color=TEXT, bold=False, anchor='nw', *, localized=False):
        font = interface_font(self.language) if localized else QFont('Malgun Gothic')
        font.setPixelSize(size)
        font.setBold(bold)
        painter.setFont(font)
        metrics = QFontMetricsF(font)
        width, height = metrics.horizontalAdvance(text), metrics.height()
        if anchor == 'ne':
            x -= width
        elif anchor in ('w', 'center'):
            if anchor == 'center':
                x -= width / 2
            y -= height / 2
        painter.setPen(QColor(color))
        painter.drawText(QPointF(x, y + metrics.ascent()), text)
        self.text_regions.append((text, QRectF(x, y, width, height), size, bold))

    @staticmethod
    def rounded(painter, x, y, w, h, radius, color):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))
        painter.drawRoundedRect(QRectF(x, y, w, h), radius, radius)

    @staticmethod
    def draw_refresh(painter, x, y, color):
        path = QPainterPath()
        for angle in range(20, 326, 3):
            point = QPointF(4.5 * math.cos(math.radians(angle)), 4.5 * math.sin(math.radians(angle)))
            path.lineTo(point) if angle != 20 else path.moveTo(point)
        end = path.currentPosition()
        theta = math.radians(323)
        direction = QPointF(-math.sin(theta), math.cos(theta))
        normal = QPointF(-direction.y(), direction.x())
        base = end - direction * 2.8
        arrow = QPolygonF([end, base + normal * 1.35, base - normal * 1.35])
        bounds = path.boundingRect().united(arrow.boundingRect())
        painter.save()
        painter.translate(x - bounds.center().x(), y - bounds.center().y())
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(color), 1.05, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))
        painter.drawPolygon(arrow)
        painter.restore()

    @staticmethod
    def draw_tool(painter, name, x, y, color):
        painter.save()
        painter.translate(x, y)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(color), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                            Qt.PenJoinStyle.RoundJoin))
        if name == 'pin':
            painter.rotate(35)
            painter.drawPolygon(QPolygonF([QPointF(a, b) for a, b in
                [(-3.5, -5.5), (3.5, -5.5), (2.4, -4), (2.4, -1), (4.5, 1.5),
                 (-4.5, 1.5), (-2.4, -1), (-2.4, -4)]]))
            painter.drawLine(QPointF(0, 1.5), QPointF(0, 6))
        else:
            gear = QPolygonF()
            for tooth in range(8):
                for angle, radius in [(-17, 4.8), (-10, 6.2), (10, 6.2), (17, 4.8)]:
                    theta = math.radians(tooth * 45 + angle)
                    gear.append(QPointF(radius * math.cos(theta), radius * math.sin(theta)))
            painter.drawPolygon(gear)
            painter.drawEllipse(QPointF(), 2.2, 2.2)
        painter.restore()

    def render_frame(self):
        dpr = self.devicePixelRatioF()
        pixel_w, pixel_h = round(self.width() * dpr), round(self.height() * dpr)
        large = QImage(pixel_w * RENDER_SCALE, pixel_h * RENDER_SCALE, QImage.Format.Format_ARGB32_Premultiplied)
        large.fill(Qt.GlobalColor.transparent)
        painter = QPainter(large)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        painter.scale(self.zoom * dpr * RENDER_SCALE, self.zoom * dpr * RENDER_SCALE)
        self.text_regions = []
        self.rounded(painter, 0, 0, WIDTH, HEIGHT, 10, BG)
        painter.setPen(QPen(QColor(TRACK), .7))
        painter.drawLine(QPointF(CONTENT_WIDTH, 11), QPointF(CONTENT_WIDTH, HEIGHT - 8))
        for name, x, y in self.toolbar_buttons():
            if self.hover == name:
                self.rounded(painter, x - 14, y - 11, 28, 22, 5, TRACK)
            active = (name == 'pin' and self.topmost) or (name == 'refresh' and self.refreshing)
            color = '#3979B8' if active else MUTED
            if name == 'refresh':
                self.draw_refresh(painter, x, y, color)
            elif name == 'close':
                painter.setPen(QPen(QColor(color), 1.05, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                painter.drawLine(QPointF(x - 3, y - 3), QPointF(x + 3, y + 3))
                painter.drawLine(QPointF(x - 3, y + 3), QPointF(x + 3, y - 3))
            else:
                self.draw_tool(painter, name, x, y, color)
        for column, heading in enumerate((self.strings.five_hours, self.strings.weekly)):
            self.text(painter, QUOTA_LEFT + column * QUOTA_STEP + QUOTA_WIDTH, 6, heading,
                      9, MUTED, True, 'ne', localized=True)
        now = time.time()
        for index, (key, nick, name, color) in enumerate(PROVIDERS):
            y = ROW_TOP + index * ROW_STEP
            result = self.results[key]
            stale = bool(result.error) or bool(result.checked_at and now - result.checked_at > POLL_SECONDS * 2)
            self.rounded(painter, 7, y, CONTENT_WIDTH - 14, ROW_HEIGHT, 6, CARD)
            if self.language == 'ko':
                self.text(painter, 14, y + 4, nick, 14, color, True)
                self.text(painter, 32, y + 8, name, 9, DIM)
            else:
                self.text(painter, 12, y + ROW_HEIGHT / 2, name, 13, color, True, 'w')
            if stale:
                self.text(painter, 92, y + 5, '!', 11, '#9B692E')
            for column, period in enumerate(('5h', 'weekly')):
                quota = result.windows.get(period, WindowQuota())
                unavailable = quota.remaining is None or (quota.resets_at is not None and quota.resets_at <= now) or bool(quota.note and quota.remaining is not None)
                x = QUOTA_LEFT + column * QUOTA_STEP
                value = '—' if unavailable else f'{quota.remaining:.0f}%'
                self.text(painter, x + QUOTA_WIDTH, y + 1, value, 14 if unavailable else 13,
                          DIM if stale or unavailable else TEXT, True, 'ne')
                self.rounded(painter, x, y + 20, QUOTA_WIDTH, 3, 1.5, TRACK)
                if not unavailable and quota.remaining > 0:
                    amount = max(1, QUOTA_WIDTH * quota.remaining / 100)
                    self.rounded(painter, x, y + 20, amount, 3, min(1.5, amount / 2), DIM if stale else color)
        painter.end()
        result = large.scaled(pixel_w, pixel_h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        result.setDevicePixelRatio(dpr)
        return result

    def invalidate(self):
        self.frame_image = None
        self.update()

    def paintEvent(self, event):
        signature = (self.size(), self.devicePixelRatioF())
        if self.frame_image is None or self.frame_signature != signature:
            self.frame_image = self.render_frame()
            self.frame_signature = signature
        painter = QPainter(self)
        painter.drawImage(QPointF(0, 0), self.frame_image)
        painter.end()

    def button_at(self, x, y):
        x, y = x / self.zoom, y / self.zoom
        for name, cx, cy in self.toolbar_buttons():
            if cx - 14 <= x <= cx + 14 and cy - 11 <= y <= cy + 11:
                return name
        for index, (key, *_) in enumerate(PROVIDERS):
            if ROW_TOP + index * ROW_STEP <= y <= ROW_TOP + index * ROW_STEP + ROW_HEIGHT:
                for column, period in enumerate(('5h', 'weekly')):
                    left = QUOTA_LEFT + column * QUOTA_STEP
                    if left - 6 <= x <= left + QUOTA_WIDTH + 6:
                        return f'quota:{key}:{period}'
        return 'drag'

    def set_hover(self, target):
        if self.hover == target:
            return
        self.hide_tooltip()
        self.hover = target
        cursor = Qt.CursorShape.PointingHandCursor if target in ('refresh', 'pin', 'settings', 'close') else Qt.CursorShape.SizeAllCursor if target == 'drag' else Qt.CursorShape.ArrowCursor
        self.setCursor(cursor)
        if target and target != 'drag':
            self.tooltip_timer.start(350)
        self.invalidate()

    def mouseMoveEvent(self, event):
        if self.drag_origin is not None:
            self.move(event.globalPosition().toPoint() - self.drag_origin)
        else:
            self.set_hover(self.button_at(event.position().x(), event.position().y()))

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self.hide_tooltip()
        target = self.button_at(event.position().x(), event.position().y())
        actions = {'refresh': self.refresh, 'pin': self.toggle_pin, 'settings': self.open_settings, 'close': self.close}
        if target in actions:
            actions[target]()
        elif target == 'drag':
            self.drag_origin = event.globalPosition().toPoint() - self.pos()

    def mouseReleaseEvent(self, event):
        if self.drag_origin is not None:
            self.drag_origin = None
            self.save_settings()

    def leaveEvent(self, event):
        self.set_hover(None)

    def hide_tooltip(self):
        self.tooltip_timer.stop()
        self.tooltip_window.hide()

    def tooltip_text(self, provider, period):
        quota = self.results[provider].windows.get(period)
        if quota is None:
            return self.strings.loading if provider in self.pending else self.strings.waiting
        return reset_label(quota, time.time(), self.language)

    def show_hover_tooltip(self):
        if not self.hover:
            return
        if self.hover.startswith('quota:'):
            _, provider, period = self.hover.split(':')
            self.show_tooltip(provider, period)
        elif self.hover in ('refresh', 'settings', 'pin', 'close'):
            self.place_tooltip(getattr(self.strings, self.hover), (CONTENT_WIDTH + WIDTH) / 2)

    def show_tooltip(self, provider, period):
        if self.hover != f'quota:{provider}:{period}':
            return
        column = 0 if period == '5h' else 1
        center = QUOTA_LEFT + column * QUOTA_STEP + QUOTA_WIDTH / 2
        self.place_tooltip(self.tooltip_text(provider, period), center)

    def place_tooltip(self, text, center):
        self.tooltip_window.setText(text)
        self.tooltip_window.adjustSize()
        cell_x = self.x() + round(center * self.zoom)
        w, h = self.tooltip_window.width(), self.tooltip_window.height()
        area = self.work_area()
        x = max(area.left(), min(cell_x - w // 2, area.right() - w + 1))
        y = self.y() - h - 6
        if y < area.top():
            y = min(self.y() + self.height() + 6, area.bottom() - h + 1)
        self.tooltip_window.move(x, y)
        self.tooltip_window.show()

    def contextMenuEvent(self, event):
        self.hide_tooltip()
        menu = QMenu(self)
        menu.setFont(interface_font(self.language))
        menu.addAction(self.strings.refresh, self.refresh)
        pin = menu.addAction(self.strings.pin)
        pin.setCheckable(True)
        pin.setChecked(self.topmost)
        pin.triggered.connect(self.toggle_pin)
        menu.addAction(self.strings.settings, self.open_settings)
        menu.addAction(self.strings.guide, self.open_guide)
        menu.addSeparator()
        menu.addAction(self.strings.close, self.close)
        menu.exec(event.globalPos())

    def open_guide(self):
        directory = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).parent
        guide = directory / ('USER_GUIDE.txt' if self.language == 'en' else f'guides/{self.language}.txt')
        if guide.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(guide)))
        else:
            page = '#readme' if self.language == 'en' else f'/blob/main/docs/README.{self.language}.md'
            QDesktopServices.openUrl(QUrl('https://github.com/do-hyng/Quota' + page))

    def toggle_pin(self):
        self.topmost = not self.topmost
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.topmost)
        self.show()
        self.save_settings()
        self.invalidate()

    def open_settings(self):
        self.hide_tooltip()
        if self.settings_dialog is None:
            self.settings_dialog = AppearanceDialog(self)
        dialog = self.settings_dialog
        for slider, value in ((dialog.size_slider, round(self.zoom * 100)), (dialog.opacity_slider, round((1 - self.opacity) * 100))):
            slider.blockSignals(True)
            slider.setValue(value)
            slider.blockSignals(False)
        dialog.size_value.setText(f'{round(self.zoom * 100)}%')
        dialog.opacity_value.setText(f'{round((1 - self.opacity) * 100)}%')
        area = self.work_area()
        x = max(area.left(), min(self.x() + self.width() - dialog.width(), area.right() - dialog.width() + 1))
        y = self.y() + self.height() + 8
        if y + dialog.height() + 32 > area.bottom():
            y = max(area.top() + 32, self.y() - dialog.height() - 40)
        dialog.move(x, y)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def apply_transparency(self, value):
        self.opacity = round(1 - max(0, min(80, int(value))) / 100, 2)
        self.setWindowOpacity(self.opacity)
        self.save_settings()

    def apply_size(self, value):
        zoom = max(.8, min(1.6, float(value) / 100))
        if zoom == self.zoom:
            return
        self.hide_tooltip()
        self.hover = None
        self.zoom = zoom
        area = self.work_area()
        self.setFixedSize(round(WIDTH * zoom), round(HEIGHT * zoom))
        self.move(max(area.left(), min(self.x(), area.right() - self.width() + 1)),
                  max(area.top(), min(self.y(), area.bottom() - self.height() + 1)))
        self.invalidate()
        self.save_settings()

    def save_settings(self):
        save_local(SETTINGS, {'x': self.x(), 'y': self.y(), 'topmost': self.topmost, 'opacity': self.opacity,
                              'zoom': self.zoom, 'language': self.language})

    def refresh(self, automatic=False):
        now = time.time()
        providers = tuple(key for key in self.results if key not in self.pending
                          and now >= self.next_allowed[key] and now - self.last_attempt[key] >= 30
                          and (not automatic or now >= self.next_refresh[key]))
        if not providers:
            return
        self.pending.update(providers)
        self.refreshing = True
        for key in providers:
            self.last_attempt[key] = now
            self.next_refresh[key] = now + POLL_SECONDS
        self.invalidate()
        self.workers = [worker for worker in self.workers if worker.is_alive()]
        worker = threading.Thread(target=fetch_all, args=(self.events.put, providers),
                                  daemon=False, name='quota-refresh')
        self.workers.append(worker)
        worker.start()

    def tick(self):
        changed = False
        while True:
            try:
                result = self.events.get_nowait()
            except queue.Empty:
                break
            self.pending.discard(result.provider)
            key = result.provider
            if key == 'claude' and result.credential_version:
                self.claude_auth_stamp = result.credential_version
            if key == 'gemini':
                # A CLI refresh may update the login itself.
                if result.credential_version:
                    self.gemini_auth_stamp = result.credential_version
                self.next_gemini_check = 0
            if result.error:
                previous = self.results[key]
                previous.error = result.error + (' · 이전 값' if previous.checked_at else '')
                self.failures[key] = min(10, self.failures[key] + 1)
                delay = result.retry_after or min(POLL_SECONDS, 30 * 2 ** self.failures[key])
                self.next_allowed[key] = time.time() + result.retry_after
                self.next_refresh[key] = time.time() + delay
            else:
                self.results[key] = result
                self.failures[key] = 0
                self.next_allowed[key] = 0
                self.next_refresh[key] = result.checked_at + POLL_SECONDS
            changed = True
        self.refreshing = bool(self.pending)
        current_auth = credential_version()
        if current_auth and current_auth != self.claude_auth_stamp and 'claude' not in self.pending:
            self.claude_auth_stamp = current_auth
            self.last_attempt['claude'] = self.next_allowed['claude'] = self.next_refresh['claude'] = 0
            self.failures['claude'] = 0
            self.results['claude'] = Usage('claude', error='로그인 갱신 · 조회 대기')
            changed = True
        if 'gemini' not in self.pending and time.monotonic() >= self.next_gemini_check:
            self.next_gemini_check = time.monotonic() + 10
            current = gemini_credential_version()
            if current is not None and current != self.gemini_auth_stamp:
                self.gemini_auth_stamp = current
                self.last_attempt['gemini'] = self.next_allowed['gemini'] = self.next_refresh['gemini'] = 0
                self.failures['gemini'] = 0
                self.results['gemini'] = Usage('gemini', error='로그인 변경 · 조회 대기')
                changed = True
        if changed:
            self.save_cache()
        if stamp(CLOSE) != self.close_stamp:
            self.close()
            return
        self.refresh(automatic=True)
        current_focus = stamp(FOCUS)
        if current_focus != self.focus_stamp:
            self.focus_stamp = current_focus
            self.show()
            self.raise_()
            self.activateWindow()
        now = int(time.time())
        if changed or now // 10 != self.last_frame_tick:
            self.last_frame_tick = now // 10
            self.invalidate()
        if (self.tooltip_window.isVisible() and self.hover and self.hover.startswith('quota:')
                and (changed or now != self.last_tooltip_tick)):
            self.last_tooltip_tick = now
            _, key, period = self.hover.split(':')
            if self.tooltip_window.text() != self.tooltip_text(key, period):
                self.show_tooltip(key, period)
                self.invalidate()

    def closeEvent(self, event):
        self.poll_timer.stop()
        self.hide_tooltip()
        if self.settings_dialog is not None:
            self.settings_dialog.close()
        self.save_settings()
        event.accept()
        if self.live_run:
            QApplication.instance().quit()


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    # Coalesce repeated shortcut clicks while a replacement is starting.
    startup = try_lock(BASE / 'startup.lock')
    if startup is None:
        return
    with startup:
        lock = single_instance(restart=getattr(sys, 'frozen', False) or '--restart' in sys.argv[1:])
        if lock is None:
            return
        app = QApplication(sys.argv)
        app.setApplicationName('Quota')
        app.setWindowIcon(QIcon(str(Path(__file__).parent / 'assets' / 'Quota.ico')))
        app.setQuitOnLastWindowClosed(True)
        widget = Widget()
        widget.show()
    try:
        app.exec()
    finally:
        # Finish a possible single-use token rotation before releasing the instance lock.
        for worker in widget.workers:
            worker.join()
        lock.close()


if __name__ == '__main__':
    main()
