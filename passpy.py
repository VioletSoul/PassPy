import sys
import os
import threading
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import Qt

# Ensure correct platform integration for macOS (not necessary on most systems, but sometimes helps with tray issues)
os.environ['QT_QPA_PLATFORM'] = 'cocoa'

# List of accounts with resource, login, and password
ACCOUNTS = [
    {'resource': 'GitHub', 'login': 'admin', 'password': 'ghp_pass'},
    {'resource': 'GitHub', 'login': 'user', 'password': 'ghu_pass'},
    {'resource': 'Router', 'login': 'admin', 'password': 'router_admin_pass'},
    {'resource': 'Router', 'login': 'user', 'password': 'router_user_pass'},
    {'resource': 'Server', 'login': 'admin', 'password': 'server_admin_pass'},
]

# Define path to the icon (PNG recommended, 32x32 for tray)
BASE_DIR = Path(__file__).parent.resolve()
ICON_PATH = BASE_DIR / 'icon.png'

def copy_password(password):
    """
    Copy the given password to the system clipboard and print info to the console.
    """
    clipboard = QApplication.clipboard()
    clipboard.setText(password)
    print(f'[INFO] Copied to clipboard: {password}')

def console_exit_monitor(app):
    """
    Reads input from the terminal in a separate thread.
    If the user types 'exit' or 'quit', the application closes.
    """
    while True:
        cmd = sys.stdin.readline()
        if cmd is None:
            continue  # Defensive: should not happen unless closed
        if cmd.strip().lower() in ('exit', 'quit'):
            print('[INFO] Console exit command received, quitting the application...')
            app.quit()
            break

print('[DEBUG] Starting application...')

# Create the main QApplication object (must be done before any Qt widgets)
app = QApplication(sys.argv)
print('[DEBUG] QApplication created.')

# Load icon for the tray. If loading fails, create a blue default pixmap.
if ICON_PATH.exists():
    icon = QIcon(str(ICON_PATH))
    if icon.isNull():
        print(f'[WARNING] Failed to load icon: {ICON_PATH}. Using default icon.')
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.blue)
        icon = QIcon(pixmap)
    else:
        print(f'[DEBUG] Icon loaded: {ICON_PATH}')
else:
    print(f'[WARNING] Icon not found: {ICON_PATH}. Using default icon.')
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.blue)
    icon = QIcon(pixmap)

# Create the system tray icon with the icon loaded above
tray = QSystemTrayIcon(icon, app)
print('[DEBUG] QSystemTrayIcon created.')

# Build the context menu for the tray icon
menu = QMenu()
print('[DEBUG] QMenu (context menu) created.')

# Store action objects to prevent Python garbage collection (otherwise slots/signals may get disconnected)
actions = []

def add_account_action(account):
    """
    Add an action for each account to the tray menu that will copy the password to clipboard.
    """
    label = f"{account['resource']} — {account['login']}"
    action = QAction(label, tray)
    # Using lambda with default argument to bind the current password (avoids late binding)
    action.triggered.connect(lambda checked, p=account['password']: copy_password(p))
    menu.addAction(action)
    actions.append(action)
    print(f'[DEBUG] Action added: {label}')

# Add a menu item and action for each account (account password is copied to clipboard on click)
for account in ACCOUNTS:
    add_account_action(account)

# Add an "Exit" action to the menu so user can exit from the tray menu as well
exit_action = QAction("Exit", tray)
exit_action.triggered.connect(app.quit)
menu.addAction(exit_action)
actions.append(exit_action)
print('[DEBUG] Exit action added.')

# Attach the built menu to the tray icon
tray.setContextMenu(menu)
print('[DEBUG] Context menu attached to tray icon.')

# Make the tray icon visible in the system tray
tray.setVisible(True)
print('[DEBUG] Tray icon set to visible.')

# Start separate thread that monitors for 'exit' or 'quit' typed in terminal
monitor_thread = threading.Thread(target=console_exit_monitor, args=(app,), daemon=True)
monitor_thread.start()
print('[DEBUG] Console input monitor thread started (type "exit" or "quit" to close the app).')

# Start the main Qt event loop; program will stay running until the user clicks "Exit" in the tray or types "exit"/"quit"
sys.exit(app.exec_())
