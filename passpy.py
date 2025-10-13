import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import Qt

os.environ['QT_QPA_PLATFORM'] = 'cocoa'

ACCOUNTS = [
    {'resource': 'GitHub', 'login': 'admin', 'password': 'ghp_pass'},
    {'resource': 'GitHub', 'login': 'user', 'password': 'ghu_pass'},
    {'resource': 'Router', 'login': 'admin', 'password': 'router_admin_pass'},
    {'resource': 'Router', 'login': 'user', 'password': 'router_user_pass'},
    {'resource': 'Server', 'login': 'admin', 'password': 'server_admin_pass'},
]

BASE_DIR = Path(__file__).parent.resolve()
ICON_PATH = BASE_DIR / 'icon.png'

def copy_password(password):
    clipboard = QApplication.clipboard()
    clipboard.setText(password)
    print(f'[INFO] Copied to clipboard: {password}')

print('[DEBUG] Starting app...')

app = QApplication(sys.argv)
print('[DEBUG] QApplication created')

if ICON_PATH.exists():
    icon = QIcon(str(ICON_PATH))
    print(f'[DEBUG] Loaded icon: {ICON_PATH}')
else:
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.blue)
    icon = QIcon(pixmap)
    print('[DEBUG] Created default icon')

tray = QSystemTrayIcon(icon, app)
print('[DEBUG] QSystemTrayIcon created')

menu = QMenu()
print('[DEBUG] QMenu created')

actions = []

def add_account_action(account):
    label = f"{account['resource']} — {account['login']}"
    action = QAction(label, tray)
    action.triggered.connect(lambda checked, p=account['password']: copy_password(p))
    menu.addAction(action)
    actions.append(action)
    print(f'[DEBUG] Action added: {label}')

for account in ACCOUNTS:
    add_account_action(account)

exit_action = QAction("Exit", tray)
exit_action.triggered.connect(app.quit)
menu.addAction(exit_action)
actions.append(exit_action)
print('[DEBUG] Exit action added')

tray.setContextMenu(menu)
print('[DEBUG] Context menu set for tray icon')
tray.setVisible(True)
print('[DEBUG] Tray icon set visible')

sys.exit(app.exec_())
