"""
High-Speed Parallel Game & Steam Directory Auto-Detector
"""

import os
import re
import string
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logger = logging.getLogger("CS2ConfigPro")

def get_system_drives():
    drives = []
    for letter in string.ascii_uppercase:
        drive = letter + ":\\"
        if os.path.exists(drive):
            drives.append(drive)
    return drives

def check_drive_for_cs2(drive_letter):
    candidates = [
        os.path.join(drive_letter, "SteamLibrary", "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
        os.path.join(drive_letter, "Games", "SteamLibrary", "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
        os.path.join(drive_letter, "Steam", "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
        os.path.join(drive_letter, "Program Files (x86)", "Steam", "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
        os.path.join(drive_letter, "Program Files", "Steam", "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None

def check_drive_for_userdata(drive_letter):
    roots = [
        os.path.join(drive_letter, "Program Files (x86)", "Steam", "userdata"),
        os.path.join(drive_letter, "Program Files", "Steam", "userdata"),
        os.path.join(drive_letter, "Steam", "userdata"),
        os.path.join(drive_letter, "SteamLibrary", "userdata"),
    ]
    for root in roots:
        if os.path.exists(root):
            for u in os.listdir(root):
                if u.isdigit():
                    cs2_cfg = os.path.join(root, u, "730", "local", "cfg")
                    loc_cfg = os.path.join(root, u, "config", "localconfig.vdf")
                    if os.path.exists(cs2_cfg):
                        return (cs2_cfg, loc_cfg if os.path.exists(loc_cfg) else "")
    return None

def find_cs2_paths_parallel():
    """Returns (cs2_cfg_path, userdata_path, steam_localconfig_path)"""
    drives = get_system_drives()
    cs2_path = ""
    userdata_path = ""
    localconfig_path = ""

    with ThreadPoolExecutor(max_workers=max(4, len(drives))) as executor:
        cs2_futures = {executor.submit(check_drive_for_cs2, d): d for d in drives}
        user_futures = {executor.submit(check_drive_for_userdata, d): d for d in drives}

        for future in as_completed(cs2_futures):
            res = future.result()
            if res and not cs2_path:
                cs2_path = res

        for future in as_completed(user_futures):
            res = future.result()
            if res and not userdata_path:
                userdata_path, localconfig_path = res

    # Fallback to Steam libraryfolders.vdf
    if not cs2_path:
        for vdf in [r"C:\Program Files (x86)\Steam\steamapps\libraryfolders.vdf", r"C:\Program Files\Steam\steamapps\libraryfolders.vdf"]:
            if os.path.exists(vdf):
                try:
                    with open(vdf, "r", encoding="utf-8", errors="ignore") as f:
                        paths = re.findall(r'\"path\"\s+\"([^\"]+)\"', f.read())
                        for p in paths:
                            cfg = os.path.join(p.replace(r"\\", os.sep), "steamapps", "common", "Counter-Strike Global Offensive", "game", "csgo", "cfg")
                            if os.path.exists(cfg):
                                cs2_path = cfg
                                break
                except Exception:
                    pass

    return cs2_path, userdata_path, localconfig_path
