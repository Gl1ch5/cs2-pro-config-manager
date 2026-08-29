"""
Main entry point for CS2 Pro Config Manager
Windows 11 Native Web UI Desktop App
"""

import os
import sys
import ctypes
import threading
import time
import webview
from backend import ConfigManagerAPI

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010

def set_windows_app_icon(app_id="cs2.pro.config.manager.v1"):
    """Sets the process AppUserModelID on Windows taskbar"""
    if os.name == 'nt':
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
        except Exception:
            pass

def apply_icon_to_window(window_title):
    """Applies app_icon.ico to the created HWND window handle and taskbar"""
    if os.name != 'nt':
        return
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ico_path = os.path.join(base_dir, 'app_icon.ico')
    if not os.path.exists(ico_path):
        return

    def _hook():
        time.sleep(0.5)
        try:
            WM_SETICON = 0x80
            ICON_SMALL = 0
            ICON_BIG = 1
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            LR_DEFAULTSIZE = 0x00000040

            h_icon = ctypes.windll.user32.LoadImageW(
                None, ico_path, IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE
            )
            if h_icon:
                hwnd = ctypes.windll.user32.FindWindowW(None, window_title)
                if hwnd:
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, h_icon)
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, h_icon)
        except Exception as e:
            print(f"[Icon] SetIcon error: {e}")

    threading.Thread(target=_hook, daemon=True).start()

def main():
    app_title = "CS2 Pro Config Manager"
    set_windows_app_icon("cs2.pro.config.manager.v1")
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(base_dir, "ui", "index.html")

    api = ConfigManagerAPI()

    # Create frameless native window conforming to Win11 Skill
    webview.create_window(
        title=app_title,
        url=f"file:///{html_path.replace(os.sep, '/')}",
        js_api=api,
        width=1100,
        height=720,
        min_size=(920, 600),
        frameless=True,
        easy_drag=False,
        background_color='#202020'
    )

    apply_icon_to_window(app_title)
    webview.start(debug=False)

if __name__ == "__main__":
    main()
