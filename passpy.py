# passpy_secure.py

import sys
import os
import threading
import signal
from pathlib import Path
from typing import List, Dict, Optional
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import Qt, QTimer

# Устанавливаем платформенный плагин Qt только на macOS (избегаем побочных эффектов на других ОС)
if sys.platform == "darwin":
    os.environ['QT_QPA_PLATFORM'] = 'cocoa'

# ВНИМАНИЕ: хранить пароли в коде небезопасно. Это демонстрационный список.
# В продакшн-использовании — храните в системном хранилище секретов или в зашифрованном файле.
ACCOUNTS: List[Dict[str, str]] = [
    {'resource': 'GitHub', 'login': 'admin', 'password': 'ghp_pass'},
    {'resource': 'GitHub', 'login': 'user', 'password': 'ghu_pass'},
    {'resource': 'Router', 'login': 'admin', 'password': 'router_admin_pass'},
    {'resource': 'Router', 'login': 'user', 'password': 'router_user_pass'},
    {'resource': 'Server', 'login': 'admin', 'password': 'server_admin_pass'},
]

BASE_DIR = Path(__file__).parent.resolve()
ICON_PATH = BASE_DIR / 'icon.png'

# Через сколько миллисекунд очищать буфер обмена после копирования пароля
CLIPBOARD_CLEAR_MS = 20_000
_clipboard_timer: Optional[QTimer] = None

def clear_clipboard_if_unchanged(password: str) -> None:
    """Очищает буфер обмена, если в нём всё ещё скопированный пароль."""
    clipboard = QApplication.clipboard()
    if clipboard.text() == password:
        clipboard.clear()
        print('[INFO] Clipboard cleared.')

def copy_password(password: str, tray: QSystemTrayIcon) -> None:
    """Копирует пароль в буфер обмена и очищает его по таймеру. В лог символы пароля не попадают."""
    global _clipboard_timer
    clipboard = QApplication.clipboard()
    clipboard.setText(password)
    print(f'[INFO] Password copied to clipboard ({len(password)} chars).')

    if _clipboard_timer is not None:
        _clipboard_timer.stop()
    _clipboard_timer = QTimer()
    _clipboard_timer.setSingleShot(True)
    _clipboard_timer.timeout.connect(lambda: clear_clipboard_if_unchanged(password))
    _clipboard_timer.start(CLIPBOARD_CLEAR_MS)

    # Попытка показать уведомление (на некоторых системах может не отобразиться)
    try:
        tray.showMessage("Password Copied", "Пароль скопирован в буфер обмена", QSystemTrayIcon.Information, 2000)
    except Exception as e:
        print(f'[DEBUG] Unable to show tray message: {e}')

def console_exit_monitor(app: QApplication) -> None:
    """
    Чтение из stdin в отдельном потоке. 'exit'/'quit' закрывают приложение.
    Если stdin не TTY или закрыт — поток завершится.
    """
    try:
        if not sys.stdin or not sys.stdin.isatty():
            # Если запускаем из GUI без терминала — не мониторим
            print('[DEBUG] stdin is not a TTY; console exit monitor disabled.')
            return
    except Exception:
        # На всякий случай не падаем
        pass

    print('[DEBUG] Console monitor active. Type "exit" or "quit" to close.')
    while True:
        cmd = sys.stdin.readline()
        if cmd == '' or cmd is None:
            # EOF — завершаем
            print('[DEBUG] stdin closed; stopping console monitor.')
            break
        if cmd.strip().lower() in ('exit', 'quit'):
            print('[INFO] Console exit command received, quitting the application...')
            app.quit()
            break

def load_tray_icon() -> QIcon:
    """Загружает иконку или создаёт синюю заглушку."""
    if ICON_PATH.exists():
        icon = QIcon(str(ICON_PATH))
        if icon.isNull():
            print(f'[WARNING] Failed to load icon: {ICON_PATH}. Using default blue icon.')
        else:
            print(f'[DEBUG] Icon loaded: {ICON_PATH}')
            return icon
    else:
        print(f'[WARNING] Icon not found: {ICON_PATH}. Using default blue icon.')

    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.blue)
    return QIcon(pixmap)

def build_menu(tray: QSystemTrayIcon, accounts: List[Dict[str, str]]) -> QMenu:
    """Создаёт меню, группируя записи по ресурсам с подменю логинов для удобства."""
    menu = QMenu()

    # Группируем по ресурсу
    by_resource: Dict[str, List[Dict[str, str]]] = {}
    for acc in accounts:
        by_resource.setdefault(acc['resource'], []).append(acc)

    # Добавляем подменю для каждого ресурса
    actions: List[QAction] = []

    for resource, items in sorted(by_resource.items()):
        if len(items) == 1:
            # Если только один логин — делаем плоскую запись
            acc = items[0]
            label = f"{resource} — {acc['login']}"
            action = QAction(label, tray)
            action.triggered.connect(lambda checked=False, p=acc['password']: copy_password(p, tray))
            menu.addAction(action)
            actions.append(action)
            print(f'[DEBUG] Action added: {label}')
        else:
            sub = menu.addMenu(resource)
            for acc in items:
                label = f"{acc['login']}"
                action = QAction(label, tray)
                action.triggered.connect(lambda checked=False, p=acc['password']: copy_password(p, tray))
                sub.addAction(action)
                actions.append(action)
                print(f'[DEBUG] Sub-action added: {resource} / {label}')

    menu.addSeparator()
    exit_action = QAction("Exit", tray)
    exit_action.triggered.connect(lambda: safe_quit(tray))
    menu.addAction(exit_action)
    actions.append(exit_action)
    print('[DEBUG] Exit action added.')

    # Храним actions в атрибуте меню, чтобы избежать GC
    menu._actions_ref = actions
    return menu

def safe_quit(tray: QSystemTrayIcon) -> None:
    """Аккуратное завершение: скрыть трей, затем выйти."""
    try:
        tray.hide()
    except Exception:
        pass
    QApplication.quit()

def setup_signals(app: QApplication, tray: QSystemTrayIcon) -> QTimer:
    """Перехват системных сигналов для корректного выхода.

    Пока работает цикл событий Qt, Python не получает управление и обработчики сигналов
    не вызываются. Поэтому возвращаем таймер, который периодически передаёт управление
    интерпретатору; его нужно сохранить в переменной на всё время работы приложения.
    """
    def handler(signum, frame):
        print(f'[INFO] Received signal {signum}, shutting down.')
        safe_quit(tray)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, handler)
        except Exception:
            # На Windows SIGTERM может не поддерживаться
            pass

    keepalive = QTimer()
    keepalive.timeout.connect(lambda: None)
    keepalive.start(200)
    return keepalive

def main() -> int:
    print('[DEBUG] Starting application...')
    app = QApplication(sys.argv)
    QApplication.setApplicationName("PassPy")
    print('[DEBUG] QApplication created.')

    if not QSystemTrayIcon.isSystemTrayAvailable():
        print('[ERROR] System tray is not available on this system.')
        return 1

    icon = load_tray_icon()
    tray = QSystemTrayIcon(icon, app)
    print('[DEBUG] QSystemTrayIcon created.')

    menu = build_menu(tray, ACCOUNTS)
    tray.setContextMenu(menu)
    print('[DEBUG] Context menu attached to tray icon.')

    tray.setVisible(True)
    print('[DEBUG] Tray icon set to visible.')

    # Поток мониторинга консоли
    monitor_thread = threading.Thread(target=console_exit_monitor, args=(app,), daemon=True)
    monitor_thread.start()
    print('[DEBUG] Console input monitor thread started (type "exit" or "quit" to close the app).')

    keepalive = setup_signals(app, tray)  # noqa: F841 (таймер должен жить до выхода)

    return app.exec_()

if __name__ == "__main__":
    sys.exit(main())
