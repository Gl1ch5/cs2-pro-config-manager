"""
Main Backend Bridge Interface (Clean Delegator Pattern)
- Supports Standalone Sensitivity Application in 1 click
- Modular Config Installation (Sensitivity is an explicit independent checkbox module)
- Dual Sync into autoexec.cfg and Steam Userdata vcfg
"""

import os
import re
import json
import shutil
import datetime
import threading
import logging

from core.win_api import move_window_delta, minimize_window, toggle_maximize_window, close_window
from core.path_finder import find_cs2_paths_parallel
from core.userdata_extractor import extract_live_user_settings, sync_convars_into_userdata
from core.comparator import categorize_cfg_text, run_smart_diff, parse_cfg_to_clean_dict
from core.backup_manager import BackupManager
from core.pro_database import ProDatabaseManager

logger = logging.getLogger("CS2ConfigPro")

class ConfigManagerAPI:
    def __init__(self):
        self.window_title = "CS2 Pro Config Manager"
        self.app_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.app_dir, "data")
        self.backup_dir = os.path.join(self.app_dir, "backups")
        self.custom_profiles_dir = os.path.join(self.app_dir, "custom_profiles")
        self.state_file = os.path.join(self.data_dir, "app_state.json")
        self.orig_user_cfg_file = os.path.join(self.data_dir, "original_user_config.cfg")

        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(self.custom_profiles_dir, exist_ok=True)

        self.cs2_cfg_path, self.userdata_path, self.steam_localconfig_path = find_cs2_paths_parallel()

        self.backup_mgr = BackupManager(self.backup_dir, self.cs2_cfg_path, self.userdata_path)
        self.pro_db = ProDatabaseManager(self.data_dir)
        self.is_syncing = False

        self._ensure_original_user_backup()
        threading.Thread(target=self._bg_sync, daemon=True).start()

    def _ensure_original_user_backup(self):
        if not os.path.exists(self.orig_user_cfg_file):
            extracted = self.extract_user_ingame_settings()
            if extracted.get("content"):
                with open(self.orig_user_cfg_file, "w", encoding="utf-8") as f:
                    f.write(extracted["content"])

    # --- WINDOW CONTROLS ---
    def move_delta(self, dx, dy):
        return move_window_delta(self.window_title, dx, dy)

    def minimize(self):
        return minimize_window(self.window_title)

    def toggle_maximize(self):
        return toggle_maximize_window(self.window_title)

    def close(self):
        return close_window(self.window_title)

    # --- APP STATE & ACTIVE CONFIG ---
    def get_app_state(self):
        default_state = {
            "show_setup_wizard": False,
            "active_config_enabled": True,
            "active_config_name": "Мой личный конфиг",
            "is_custom_installed": False,
            "installed_player_name": ""
        }
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    default_state.update(json.load(f))
            except Exception:
                pass
        return default_state

    def save_app_state(self, state):
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

    def set_wizard_completed(self, dont_show_again=True):
        state = self.get_app_state()
        state["show_setup_wizard"] = not dont_show_again
        self.save_app_state(state)
        return {"success": True}

    def toggle_active_config(self, enable):
        if not self.cs2_cfg_path or not os.path.exists(self.cs2_cfg_path):
            return {"success": False, "message": "Папка CS2 cfg не найдена"}

        state = self.get_app_state()
        autoexec = os.path.join(self.cs2_cfg_path, "autoexec.cfg")
        autoexec_disabled = os.path.join(self.cs2_cfg_path, "autoexec.cfg.disabled")

        if enable:
            if os.path.exists(autoexec_disabled) and not os.path.exists(autoexec):
                shutil.move(autoexec_disabled, autoexec)
            elif not os.path.exists(autoexec):
                extracted = self.extract_user_ingame_settings()
                with open(autoexec, "w", encoding="utf-8") as f:
                    f.write(extracted["content"])
            state["active_config_enabled"] = True
            self.save_app_state(state)
            return {"success": True, "enabled": True, "message": "Конфиг активен в игре"}
        else:
            if os.path.exists(autoexec):
                if os.path.exists(autoexec_disabled):
                    os.remove(autoexec_disabled)
                shutil.move(autoexec, autoexec_disabled)
            state["active_config_enabled"] = False
            self.save_app_state(state)
            return {"success": True, "enabled": False, "message": "Конфиг отключен (Стандартные настройки игры)"}

    # --- IN-GAME USERDATA EXTRACTION & CURRENT CONFIG ---
    def extract_user_ingame_settings(self):
        return extract_live_user_settings(self.userdata_path)

    def get_current_user_config(self):
        autoexec = os.path.join(self.cs2_cfg_path, "autoexec.cfg") if self.cs2_cfg_path else ""
        content = ""

        if os.path.exists(autoexec) and os.path.getsize(autoexec) > 20:
            try:
                with open(autoexec, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                pass

        if not content.strip():
            extracted = self.extract_user_ingame_settings()
            content = extracted["content"]

        categories = categorize_cfg_text(content)
        return {
            "success": True,
            "content": content,
            "categories": categories,
            "path": autoexec or self.userdata_path
        }

    def save_current_user_config(self, content):
        if not self.cs2_cfg_path or not os.path.exists(self.cs2_cfg_path):
            return {"success": False, "message": "Папка CS2 cfg не найдена"}
        
        self.create_backup(label="Ручное_редактирование")
        autoexec = os.path.join(self.cs2_cfg_path, "autoexec.cfg")
        try:
            clean_content = content.strip()
            if "host_writeconfig" not in clean_content:
                clean_content += "\n\nhost_writeconfig\n"

            with open(autoexec, "w", encoding="utf-8") as f:
                f.write(clean_content)

            parsed_kv = parse_cfg_to_clean_dict(clean_content)
            sync_convars_into_userdata(self.userdata_path, parsed_kv)

            state = self.get_app_state()
            state["active_config_enabled"] = True
            state["active_config_name"] = "Мой личный конфиг"
            state["is_custom_installed"] = False
            state["installed_player_name"] = ""
            self.save_app_state(state)
            return {"success": True, "message": "Конфиг сохранён в autoexec.cfg!"}
        except Exception as e:
            return {"success": False, "message": f"Ошибка сохранения: {e}"}

    def restore_original_user_config(self):
        if not self.cs2_cfg_path or not os.path.exists(self.cs2_cfg_path):
            return {"success": False, "message": "Папка CS2 cfg не найдена"}

        content = ""
        if os.path.exists(self.orig_user_cfg_file):
            try:
                with open(self.orig_user_cfg_file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                pass

        if not content.strip():
            extracted = self.extract_user_ingame_settings()
            content = extracted["content"]

        autoexec = os.path.join(self.cs2_cfg_path, "autoexec.cfg")
        with open(autoexec, "w", encoding="utf-8") as f:
            f.write(content)

        parsed_kv = parse_cfg_to_clean_dict(content)
        sync_convars_into_userdata(self.userdata_path, parsed_kv)

        state = self.get_app_state()
        state["active_config_enabled"] = True
        state["active_config_name"] = "Мой личный конфиг"
        state["is_custom_installed"] = False
        state["installed_player_name"] = ""
        self.save_app_state(state)

        return {
            "success": True,
            "message": "Ваш оригинальный конфиг успешно возвращен в игру!",
            "content": content
        }

    # --- STANDALONE SENSITIVITY APPLIER (1-CLICK SLOT) ---
    def apply_single_sensitivity(self, sens_value, zoom_sens_value="1.0"):
        """
        Standalone method to apply ONLY sensitivity into the game and user config in 1 click.
        """
        sens_str = str(sens_value).strip()
        zoom_str = str(zoom_sens_value).strip()
        
        # 1. Update Steam userdata vcfg directly
        sync_convars_into_userdata(self.userdata_path, {
            "sensitivity": sens_str,
            "zoom_sensitivity_ratio": zoom_str
        })

        # 2. Update autoexec.cfg if exists
        autoexec_file = os.path.join(self.cs2_cfg_path, "autoexec.cfg") if self.cs2_cfg_path else ""
        if os.path.exists(autoexec_file):
            try:
                with open(autoexec_file, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                
                # Replace or append
                if re.search(r'sensitivity\s+[\"\']?[^\"\';\n]+[\"\']?', text, re.IGNORECASE):
                    text = re.sub(r'sensitivity\s+[\"\']?[^\"\';\n]+[\"\']?', f'sensitivity "{sens_str}"', text, flags=re.IGNORECASE)
                else:
                    text += f'\nsensitivity "{sens_str}"\n'

                with open(autoexec_file, "w", encoding="utf-8") as f:
                    f.write(text)
            except Exception as e:
                logger.warning(f"Error writing sens to autoexec: {e}")

        logger.info(f"Standalone sensitivity updated: {sens_str}")
        return {
            "success": True,
            "message": f"Чувствительность {sens_str} успешно применена в CS2!",
            "sensitivity": sens_str
        }

    # --- MODULAR CONFIG INSTALLATION (DUAL AUTOEXEC + STEAM USERDATA SYNC) ---
    def apply_modular_config(self, player_name, selected_categories, create_auto_backup=True):
        if not self.cs2_cfg_path or not os.path.exists(self.cs2_cfg_path):
            return {"success": False, "message": "Папка CS2 cfg не найдена"}

        backup_res = None
        if create_auto_backup:
            backup_res = self.create_backup(label=f"До_установки_{player_name}")

        cfg_data = self.get_player_config_data(player_name)
        if not cfg_data.get("success"):
            return cfg_data

        categories = cfg_data["categories"]
        player = cfg_data["player"]
        lines = [f"// ===== PRO CONFIG: {player_name} ({datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}) ====="]
        applied = []
        applied_convars = {}

        for cat_name, is_enabled in selected_categories.items():
            if is_enabled and cat_name in categories and categories[cat_name]:
                applied.append(cat_name)
                lines.append(f"\n// --- Category: {cat_name.upper()} ---")
                lines.extend(categories[cat_name])
                
                # Parse for direct userdata injection
                for cmd_line in categories[cat_name]:
                    parts = cmd_line.strip().split(maxsplit=1)
                    if len(parts) == 2 and not parts[0].startswith(("bind", "alias", "//")):
                        k = parts[0].strip('"').lower()
                        v = parts[1].strip('"').strip(';')
                        applied_convars[k] = v

        # If sensitivity is checked, ensure player sensitivity is added even if not in raw cfg text
        if selected_categories.get("sensitivity"):
            player_sens = player.get("sens", "2.0")
            applied_convars["sensitivity"] = str(player_sens)
            applied_convars["zoom_sensitivity_ratio"] = "1.0"
            if "sensitivity" not in applied:
                applied.append("sensitivity")
                lines.append(f'\nsensitivity "{player_sens}"\nzoom_sensitivity_ratio "1.0"\n')

        lines.append("\n// Direct host write config\nhost_writeconfig\n")
        lines.append("// ===== END PRO CONFIG =====\n")
        applied_text = "\n".join(lines)

        # 1. Write autoexec.cfg
        autoexec_file = os.path.join(self.cs2_cfg_path, "autoexec.cfg")
        with open(autoexec_file, "w", encoding="utf-8") as f:
            f.write(applied_text)

        # 2. Directly sync applied convars (crosshair, sens, viewmodel, hud) into Steam Userdata vcfg!
        sync_convars_into_userdata(self.userdata_path, applied_convars)

        # 3. Update app state
        state = self.get_app_state()
        state["active_config_enabled"] = True
        state["active_config_name"] = f"Конфиг {player_name}"
        state["is_custom_installed"] = True
        state["installed_player_name"] = player_name
        self.save_app_state(state)

        logger.info(f"Dual-applied {player_name} config with {len(applied_convars)} convars synced!")
        return {
            "success": True,
            "message": f"Конфиг {player_name} успешно установлен в игру и применен к прицелу и сенсе!",
            "player_name": player_name,
            "modules_count": len(applied),
            "modules": applied,
            "backup_created": backup_res is not None,
            "installed_file": autoexec_file
        }

    # --- PRO PLAYERS & COMPARISON ---
    def get_players(self, search="", team=""):
        res = self.pro_db.cached_players
        if search:
            s = search.lower().strip()
            res = [p for p in res if s in p.get("name", "").lower() or s in p.get("team", "").lower()]
        if team and team != "all":
            res = [p for p in res if p.get("team", "").lower() == team.lower()]
        return res

    def get_player_config_data(self, player_name):
        player, raw_cfg = self.pro_db.get_player_config(player_name)
        if not player:
            return {"success": False, "message": "Игрок не найден"}
        categories = categorize_cfg_text(raw_cfg)
        return {"success": True, "player": player, "raw_cfg": raw_cfg, "categories": categories}

    def compare_config_with_player(self, player_name, category_filter="all"):
        current_res = self.get_current_user_config()
        player_res = self.get_player_config_data(player_name)
        if not player_res.get("success"):
            return {"success": False, "message": "Конфиг игрока не найден"}

        diffs = run_smart_diff(current_res["content"], player_res["raw_cfg"], category_filter)
        return {
            "success": True,
            "player_name": player_name,
            "differences_count": len(diffs),
            "differences": diffs[:40],
            "total_differences": len(diffs)
        }

    def save_as_custom_profile(self, profile_name, content):
        clean_name = re.sub(r'[^a-zA-Z0-9_\-\u0400-\u04FF]', '_', profile_name)
        pfile = os.path.join(self.custom_profiles_dir, f"{clean_name}.cfg")
        try:
            with open(pfile, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "message": f"Профиль '{profile_name}' успешно сохранён!"}
        except Exception as e:
            return {"success": False, "message": f"Ошибка: {e}"}

    # --- BACKUP DELEGATES ---
    def create_backup(self, label=""):
        return self.backup_mgr.create_backup(label)

    def get_backups_list(self):
        return self.backup_mgr.get_backups_list()

    def restore_backup(self, backup_name):
        return self.backup_mgr.restore_backup(backup_name)

    # --- SYNC DELEGATES ---
    def _bg_sync(self):
        self.sync_database()

    def sync_database(self):
        if self.is_syncing:
            return {"success": False, "message": "Синхронизация уже выполняется"}
        self.is_syncing = True
        res = self.pro_db.sync_online()
        self.is_syncing = False
        return res

    def get_system_status(self):
        state = self.get_app_state()
        return {
            "cs2_cfg_path": self.cs2_cfg_path,
            "cs2_found": os.path.exists(self.cs2_cfg_path) if self.cs2_cfg_path else False,
            "userdata_path": self.userdata_path,
            "userdata_found": os.path.exists(self.userdata_path) if self.userdata_path else False,
            "backups_count": len(self.get_backups_list()),
            "players_count": len(self.pro_db.cached_players),
            "is_syncing": self.is_syncing,
            "active_config_enabled": state["active_config_enabled"],
            "active_config_name": state.get("active_config_name", "Мой личный конфиг"),
            "is_custom_installed": state.get("is_custom_installed", False),
            "installed_player_name": state.get("installed_player_name", "")
        }

    def set_custom_cs2_path(self, path):
        if os.path.exists(path):
            self.cs2_cfg_path = path
            self.backup_mgr.cs2_cfg_path = path
            return {"success": True, "message": "Путь обновлен"}
        return {"success": False, "message": "Указанный путь не существует"}
