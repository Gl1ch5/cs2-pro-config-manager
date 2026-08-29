"""
Windows 11 Native Win32 Window Management & System Helpers
"""

import os
import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32

class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG)
    ]

SWP_NOSIZE = 0x0001
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SW_MINIMIZE = 6
SW_MAXIMIZE = 3
SW_RESTORE = 9

def get_app_hwnd(window_title):
    hwnd = ctypes.windll.user32.FindWindowW(None, window_title)
    return hwnd if hwnd != 0 else None

def move_window_delta(window_title, dx, dy):
    hwnd = get_app_hwnd(window_title)
    if hwnd:
        rect = RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            user32.SetWindowPos(
                hwnd, 0,
                rect.left + int(dx), rect.top + int(dy), 0, 0,
                SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
            )
            return True
    return False

def minimize_window(window_title):
    hwnd = get_app_hwnd(window_title)
    if hwnd:
        user32.ShowWindow(hwnd, SW_MINIMIZE)
        return True
    return False

def toggle_maximize_window(window_title):
    hwnd = get_app_hwnd(window_title)
    if hwnd:
        if user32.IsZoomed(hwnd):
            user32.ShowWindow(hwnd, SW_RESTORE)
            return False
        else:
            user32.ShowWindow(hwnd, SW_MAXIMIZE)
            return True
    return False

def close_window(window_title):
    hwnd = get_app_hwnd(window_title)
    if hwnd:
        user32.PostMessageW(hwnd, 0x0010, 0, 0)
        return True
    return False
