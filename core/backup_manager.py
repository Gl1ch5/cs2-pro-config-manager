"""
Backup System (Ninja Backup)
"""

import os
import json
import shutil
import datetime
import re
import logging

logger = logging.getLogger("CS2ConfigPro")

class BackupManager:
    def __init__(self, backup_dir, cs2_cfg_path, userdata_path):
        self.backup_dir = backup_dir
        self.cs2_cfg_path = cs2_cfg_path
        self.userdata_path = userdata_path
        os.makedirs(self.backup_dir, exist_ok=True)

    def create_backup(self, label=""):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        name = f"backup_{timestamp}"
        if label:
            clean_label = re.sub(r'[^a-zA-Z0-9_\-\u0400-\u04FF]', '_', label)
            name += f"_{clean_label}"
        
        target_dir = os.path.join(self.backup_dir, name)
        os.makedirs(target_dir, exist_ok=True)
        
        copied_files = []
        if self.cs2_cfg_path and os.path.exists(self.cs2_cfg_path):
            game_backup = os.path.join(target_dir, "game_cfg")
            os.makedirs(game_backup, exist_ok=True)
            for item in os.listdir(self.cs2_cfg_path):
                if item.endswith(".cfg") or item.endswith(".txt"):
                    s = os.path.join(self.cs2_cfg_path, item)
                    d = os.path.join(game_backup, item)
                    if os.path.isfile(s):
                        shutil.copy2(s, d)
                        copied_files.append(f"game/{item}")

        if self.userdata_path and os.path.exists(self.userdata_path):
            user_backup = os.path.join(target_dir, "userdata_cfg")
            os.makedirs(user_backup, exist_ok=True)
            for item in os.listdir(self.userdata_path):
                s = os.path.join(self.userdata_path, item)
                d = os.path.join(user_backup, item)
                if os.path.isfile(s):
                    shutil.copy2(s, d)
                    copied_files.append(f"user/{item}")

        meta = {
            "name": name,
            "label": label or "Автоматический бэкап",
            "timestamp": timestamp,
            "created_at": datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "files_count": len(copied_files),
            "files": copied_files
        }
        with open(os.path.join(target_dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

        logger.info(f"Backup created: {name}")
        return {"success": True, "message": f"Резервная копия создана ({len(copied_files)} файлов)", "meta": meta}

    def get_backups_list(self):
        backups = []
        if not os.path.exists(self.backup_dir):
            return []
        
        for folder in sorted(os.listdir(self.backup_dir), reverse=True):
            fpath = os.path.join(self.backup_dir, folder)
            if os.path.isdir(fpath):
                meta_path = os.path.join(fpath, "meta.json")
                if os.path.exists(meta_path):
                    try:
                        with open(meta_path, "r", encoding="utf-8") as f:
                            backups.append(json.load(f))
                    except Exception:
                        pass
                else:
                    backups.append({
                        "name": folder,
                        "label": folder,
                        "created_at": folder,
                        "files_count": len(os.listdir(fpath))
                    })
        return backups

    def restore_backup(self, backup_name):
        bpath = os.path.join(self.backup_dir, backup_name)
        if not os.path.exists(bpath):
            return {"success": False, "message": "Бэкап не найден"}
        
        game_backup = os.path.join(bpath, "game_cfg")
        if os.path.exists(game_backup) and self.cs2_cfg_path and os.path.exists(self.cs2_cfg_path):
            for item in os.listdir(game_backup):
                s = os.path.join(game_backup, item)
                d = os.path.join(self.cs2_cfg_path, item)
                if os.path.isfile(s):
                    shutil.copy2(s, d)

        user_backup = os.path.join(bpath, "userdata_cfg")
        if os.path.exists(user_backup) and self.userdata_path and os.path.exists(self.userdata_path):
            for item in os.listdir(user_backup):
                s = os.path.join(user_backup, item)
                d = os.path.join(self.userdata_path, item)
                if os.path.isfile(s):
                    shutil.copy2(s, d)

        return {"success": True, "message": f"Конфиг успешно восстановлен из '{backup_name}'!"}
