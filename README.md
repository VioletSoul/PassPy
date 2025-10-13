# Password Tray App

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?style=flat&logo=qt&logoColor=white)
![Tray App](https://img.shields.io/badge/Tray_App-✓-blue)
![Cross-platform](https://img.shields.io/badge/Cross--platform-✓-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)
![Repo Size](https://img.shields.io/github/repo-size/VioletSoul/PassPy)
![Code Size](https://img.shields.io/github/languages/code-size/VioletSoul/PassPy)
[![Stars](https://img.shields.io/github/stars/VioletSoul/PassPy.svg?style=social)](https://github.com/VioletSoul/PassPy)
[![Last Commit](https://img.shields.io/github/last-commit/VioletSoul/PassPy.svg)](https://github.com/VioletSoul/PassPy/commits/main)

A simple, cross-platform system tray application written in Python using PyQt5.  
It lets you quickly copy passwords for different accounts and resources directly from your system tray — no main window required.

---

## ✨ Features

- Quick access to passwords from the tray menu
- Supports multiple resources and logins (e.g., several “admin” accounts for different services)
- Custom tray icon support (with fallback to a default blue icon)
- Cross-platform: works on Windows, macOS, and Linux
- Can quit either via tray menu or by typing “exit” / “quit” in the terminal
- Detailed debug output in the console for troubleshooting and development

---

## 🚀 Installation

1. Clone the repository or download the script.
2. Install PyQt5 (if not already installed):

```
pip install PyQt5
```

3. (Optional) Place your file `icon.png` in the same directory as the script for a custom tray icon (32x32 PNG recommended).

---

## 🛠️ Usage

1. Run the script:

```
python passpy.py
```

2. The app icon will appear in your system tray.
3. Right-click the tray icon to open the menu. (On macOS, a regular left-click may also open it.)
4. Click a menu item (“Resource — Login”) to copy its password to the clipboard.
5. Select “Exit” in the tray menu or type “exit” or “quit” in the terminal to close the application.

---

## ⚙️ Customization

Add or remove accounts by editing the ACCOUNTS list:

```
ACCOUNTS = [
{'resource': 'GitHub', 'login': 'admin', 'password': 'ghp_pass'},
{'resource': 'Email', 'login': 'admin', 'password': 'mail_admin_pass'},
{'resource': 'Server', 'login': 'root', 'password': 'server_root_pass'},
]
```

Change the tray icon by placing your own `icon.png` in the script directory. If the icon is missing or invalid, a default blue icon will be used.

Enable extra debug logging: the script prints step-by-step debug info (icon loading, menu creation, clipboard actions, quitting logic). Comment out the lines with `print('[DEBUG] ...')` for a silent launcher.

---

## 🐞 Troubleshooting

- No tray icon appears: ensure your OS supports tray icons and PyQt5 is installed. On some Linux desktops, you may need legacy tray support.
- ModuleNotFoundError: install PyQt5:

```
pip install PyQt5
```

- Icon not showing: confirm `icon.png` is a valid PNG (ideally 32x32) in the script’s folder.
- Clipboard issues: some desktop environments restrict clipboard access for tray apps.
- Menu does not open: try launching from a terminal or restarting the desktop environment. On macOS, normal clicks can open the menu.
- Debug output missing or stuck: check terminal settings and ensure Python 3 is used.

---

## 📄 License

MIT License

---

## 👤 Author

Created by VioletSoul
