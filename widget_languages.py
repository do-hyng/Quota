"""Quota interface strings. Locale IDs stored in widget-settings.json stay stable."""
from typing import NamedTuple


class Language(NamedTuple):
    name: str
    language: str
    settings: str
    services: str
    size: str
    smaller: str
    larger: str
    transparency: str
    opaque: str
    transparent: str
    defaults: str
    close: str
    refresh: str
    pin: str
    guide: str
    five_hours: str
    weekly: str
    loading: str
    waiting: str
    no_window: str
    no_value: str
    restricted: str
    no_reset: str
    checking: str
    reset: str
    under_minute: str
    day: str
    hour: str
    minute: str
    separator: str = ' '


LANGUAGES = {
    'en': Language(
        'English', 'Language', 'Settings', 'Services to show',
        'Size', 'Smaller', 'Larger', 'Transparency', 'Opaque', 'More transparent',
        'Defaults', 'Close', 'Refresh now', 'Always on top', 'User guide',
        '5 hours', 'Weekly', 'Loading…', 'Waiting for data', 'No separate limit',
        'Value unavailable', 'Access restricted · Check the CLI', 'Reset time unavailable',
        'Checking for a reset…', 'Resets in {}', 'Resets in under a minute', 'd', 'h', 'm'),
    'ko': Language(
        '한국어', '언어', '설정', '표시할 서비스',
        '크기', '작게', '크게', '투명도', '불투명', '더 투명하게',
        '기본값', '닫기', '지금 새로고침', '항상 위에 표시', '사용 설명서',
        '5시간', '주간', '조회 중', '조회 대기', '별도 표시 없음',
        '잔량 정보 없음', '이용 제한 · CLI에서 확인', '초기화 시간 정보 없음',
        '초기화 확인 중', '{} 뒤 초기화', '1분 이내 초기화', '일', '시간', '분'),
    'ja': Language(
        '日本語', '言語', '設定', '表示するサービス',
        'サイズ', '小さく', '大きく', '透明度', '不透明', 'より透明に',
        '既定値に戻す', '閉じる', '今すぐ更新', '常に最前面に表示', 'ユーザーガイド',
        '5時間', '1週間', '読み込み中…', 'データを待っています', '個別の上限はありません',
        '残りの利用枠を取得できません', '利用制限あり · CLIで確認', 'リセット時刻がわかりません',
        'リセットを確認中…', 'あと{}でリセット', '1分以内にリセット', '日', '時間', '分', ''),
    'zh-CN': Language(
        '简体中文', '语言', '设置', '要显示的服务',
        '大小', '缩小', '放大', '透明度', '不透明', '更透明',
        '恢复默认设置', '关闭', '立即刷新', '始终置顶', '使用指南',
        '5小时', '每周', '正在获取用量…', '等待更新', '未单独设限',
        '暂无剩余额度信息', '使用受限 · 请查看 CLI', '未提供重置时间',
        '正在检查重置状态…', '{}后重置', '1分钟内重置', '天', '小时', '分钟', ''),
    'zh-TW': Language(
        '繁體中文', '語言', '設定', '要顯示的服務',
        '大小', '縮小', '放大', '透明度', '不透明', '更透明',
        '還原預設值', '關閉', '立即重新整理', '視窗置頂', '使用說明',
        '5小時', '每週', '正在取得用量…', '等待更新', '未單獨設限',
        '無法取得剩餘額度', '使用受限 · 請查看 CLI', '未提供重設時間',
        '正在確認重設狀態…', '{}後重設', '1分鐘內重設', '天', '小時', '分鐘', ''),
    'es': Language(
        'Español', 'Idioma', 'Configuración', 'Servicios visibles',
        'Tamaño', 'Más pequeño', 'Más grande', 'Transparencia', 'Opaco', 'Más transparente',
        'Restablecer', 'Cerrar', 'Actualizar ahora', 'Siempre en primer plano', 'Guía de uso',
        '5 h', 'Semanal', 'Consultando…', 'Esperando datos', 'Sin límite específico',
        'No hay datos disponibles', 'Acceso restringido · Consulta la CLI', 'Hora de restablecimiento no disponible',
        'Actualizando el límite…', 'Se restablece en {}', 'Se restablece en menos de un minuto',
        ' d', ' h', ' min'),
    'fr': Language(
        'Français', 'Langue', 'Paramètres', 'Services à afficher',
        'Taille', 'Plus petit', 'Plus grand', 'Transparence', 'Opaque', 'Plus transparent',
        'Réinitialiser', 'Fermer', 'Actualiser', 'Toujours au premier plan', 'Guide d’utilisation',
        '5 heures', 'Semaine', 'Chargement…', 'En attente de données', 'Aucun plafond spécifique',
        'Données indisponibles', 'Accès limité · Vérifiez la CLI', 'Heure de réinitialisation inconnue',
        'Vérification du quota…', 'Réinitialisation dans {}', 'Réinitialisation dans moins d’une minute',
        ' j', ' h', ' min'),
    'de': Language(
        'Deutsch', 'Sprache', 'Einstellungen', 'Angezeigte Dienste',
        'Größe', 'Kleiner', 'Größer', 'Transparenz', 'Undurchsichtig', 'Transparenter',
        'Zurücksetzen', 'Schließen', 'Jetzt aktualisieren', 'Immer im Vordergrund', 'Anleitung',
        '5 Stunden', 'Woche', 'Wird geladen…', 'Warten auf Daten', 'Kein separates Limit',
        'Wert nicht verfügbar', 'Zugriff eingeschränkt · CLI prüfen', 'Kein Reset-Zeitpunkt verfügbar',
        'Limit wird geprüft…', 'Nächster Reset in {}', 'Nächster Reset in weniger als einer Minute',
        ' Tagen', ' Std.', ' Min.'),
    'pt-BR': Language(
        'Português (Brasil)', 'Idioma', 'Configurações', 'Serviços exibidos',
        'Tamanho', 'Menor', 'Maior', 'Transparência', 'Opaco', 'Mais transparente',
        'Restaurar padrões', 'Fechar', 'Atualizar agora', 'Sempre em primeiro plano', 'Guia do usuário',
        '5 horas', 'Semanal', 'Consultando…', 'Aguardando dados', 'Sem limite específico',
        'Dados indisponíveis', 'Acesso restrito · Consulte a CLI', 'Horário de renovação indisponível',
        'Verificando o limite…', 'O limite será renovado em {}', 'O limite será renovado em menos de um minuto',
        ' d', ' h', ' min'),
    'ru': Language(
        'Русский', 'Язык', 'Настройки', 'Отображаемые сервисы',
        'Размер', 'Меньше', 'Больше', 'Прозрачность', 'Непрозрачно', 'Прозрачнее',
        'По умолчанию', 'Закрыть', 'Обновить сейчас', 'Поверх всех окон', 'Руководство',
        '5 часов', 'Неделя', 'Загрузка…', 'Ожидание данных', 'Нет отдельного лимита',
        'Значение недоступно', 'Доступ ограничен · Проверьте CLI', 'Время сброса неизвестно',
        'Проверяем лимит…', 'Сброс через {}', 'До сброса меньше минуты',
        ' дн.', ' ч', ' мин'),
}


def language_code(value):
    return value if isinstance(value, str) and value in LANGUAGES else 'en'


def reset_label(quota, now, language='en'):
    strings = LANGUAGES[language]
    if quota.note:
        # Translate optional display notes for all locales.
        return {'별도 표시 없음': strings.no_window, '수치 제공 안 됨': strings.no_value,
                '이용 제한 · CLI에서 확인': strings.restricted,
                '조회 중': strings.loading, '조회 대기': strings.waiting}.get(quota.note, strings.no_value)
    if quota.resets_at is None:
        return strings.no_reset
    seconds = quota.resets_at - now
    if seconds <= 0:
        return strings.checking
    days, hours, minutes = int(seconds // 86400), int(seconds % 86400 // 3600), int(seconds % 3600 // 60)
    if days:
        day = ' Tag' if language == 'de' and days == 1 else strings.day
        parts = [f'{days}{day}']
        if hours:
            parts.append(f'{hours}{strings.hour}')
    elif hours:
        parts = [f'{hours}{strings.hour}']
        if minutes:
            parts.append(f'{minutes}{strings.minute}')
    elif minutes:
        parts = (f'{minutes}{strings.minute}',)
    else:
        return strings.under_minute
    return strings.reset.format(strings.separator.join(parts))


# Never interpolate free-form CLI output.
_STATUS = {
    'en': ('Sign in via {}', 'Install {}', 'Unsupported CLI version', 'Local check disabled', 'Last checked {}', 'Account changed'),
    'ko': ('공식 CLI에서 로그인 · {}', '{} 설치 필요', '지원되지 않는 CLI 버전', '로컬 조회 중단', '이전 조회 {}', '계정 변경됨'),
    'ja': ('{} でログイン', '{} をインストール', '未対応の CLI バージョン', 'ローカル確認を停止しました', '前回の取得 {}', 'アカウントが変わりました'),
    'zh-CN': ('请用 {} 登录', '请安装 {}', '不支持此 CLI 版本', '已停止本地查询', '上次查询 {}', '账号已切换'),
    'zh-TW': ('請使用 {} 登入', '請安裝 {}', '不支援此 CLI 版本', '已停止本機查詢', '上次查詢 {}', '帳號已切換'),
    'es': ('Inicia sesión con {}', 'Instala {}', 'Versión de CLI no compatible', 'Consulta local desactivada', 'Última consulta {}', 'La cuenta ha cambiado'),
    'fr': ('Connexion via {}', 'Installez {}', 'Version de la CLI incompatible', 'Vérification locale désactivée', 'Dernière vérification {}', 'Compte modifié'),
    'de': ('Anmelden mit {}', '{} installieren', 'CLI-Version nicht unterstützt', 'Lokale Abfrage deaktiviert', 'Zuletzt geprüft {}', 'Konto gewechselt'),
    'pt-BR': ('Entre com {}', 'Instale {}', 'Versão da CLI incompatível', 'Consulta local desativada', 'Última consulta {}', 'Conta alterada'),
    'ru': ('Войдите через {}', 'Установите {}', 'Версия CLI не поддерживается', 'Локальная проверка отключена', 'Последняя проверка {}', 'Аккаунт изменён'),
}


def status_label(language, provider, code):
    login, install, unsupported, blocked, previous, changed = _STATUS[language]
    command = {'codex': 'codex login', 'claude': 'claude auth login', 'gemini': 'agy login'}[provider]
    return {'login': login.format(command), 'missing': install.format(command.split()[0]),
            'unsupported': unsupported, 'blocked': blocked, 'previous': previous,
            'changed': changed}.get(code, LANGUAGES[language].no_value)
