"""
Pro Players Database, Local Caching, and Online Sync
"""

import os
import re
import io
import json
import zipfile
import urllib.request
import ssl
import logging

logger = logging.getLogger("CS2ConfigPro")

class ProDatabaseManager:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.cfg_cache_dir = os.path.join(data_dir, "cfg_cache")
        self.db_file = os.path.join(data_dir, "pro_database.json")
        os.makedirs(self.cfg_cache_dir, exist_ok=True)
        self.cached_players = self.load_database()

    def get_default_pro_players(self):
        return [
            {
                "name": "m0NESY",
                "team": "G2 Esports",
                "role": "AWPer",
                "avatar": "https://prosettings.net/wp-content/uploads/m0nesy-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/m0nesy.zip",
                "sens": "2.30",
                "dpi": "400",
                "edpi": "920",
                "res": "1280x960 (4:3 Stretched)",
                "hz": "360Hz",
                "mouse": "Logitech G Pro X Superlight 2",
                "description": "Илья Осипов — снайпер команды G2 Esports."
            },
            {
                "name": "s1mple",
                "team": "Natus Vincere",
                "role": "AWPer / Star",
                "avatar": "https://prosettings.net/wp-content/uploads/s1mple-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/s1mple.zip",
                "sens": "3.09",
                "dpi": "400",
                "edpi": "1236",
                "res": "1280x960 (4:3 Stretched)",
                "hz": "360Hz",
                "mouse": "ZOWIE EC2-CW",
                "description": "Александр Костылев — легендарный игрок CS."
            },
            {
                "name": "donk",
                "team": "Team Spirit",
                "role": "Rifler / Entry",
                "avatar": "https://prosettings.net/wp-content/uploads/donk-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/donk.zip",
                "sens": "1.25",
                "dpi": "800",
                "edpi": "1000",
                "res": "1280x960 (4:3 Stretched)",
                "hz": "540Hz",
                "mouse": "Logitech G Pro X Superlight",
                "description": "Данил Крышковец — феномен и MVP IEM Katowice 2024."
            },
            {
                "name": "NiKo",
                "team": "Falcons / G2",
                "role": "Rifler / Star",
                "avatar": "https://prosettings.net/wp-content/uploads/niko-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/niko.zip",
                "sens": "1.40",
                "dpi": "400",
                "edpi": "560",
                "res": "1152x864 (4:3 Stretched)",
                "hz": "360Hz",
                "mouse": "Razer DeathAdder V3 Pro",
                "description": "Никола Ковач — рифлер мирового уровня."
            },
            {
                "name": "ZywOo",
                "team": "Team Vitality",
                "role": "AWPer / Star",
                "avatar": "https://prosettings.net/wp-content/uploads/zywoo-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/zywoo.zip",
                "sens": "2.00",
                "dpi": "400",
                "edpi": "800",
                "res": "1280x960 (4:3 Stretched)",
                "hz": "360Hz",
                "mouse": "Pulsar X2 Wireless",
                "description": "Матьё Эрбо — трехкратный лучший игрок года."
            },
            {
                "name": "ropz",
                "team": "Team Vitality",
                "role": "Lurker",
                "avatar": "https://prosettings.net/wp-content/uploads/ropz-30x30-fitcontain-s1.png",
                "zip_url": "https://prosettings.net/wp-content/uploads/ropz.zip",
                "sens": "1.77",
                "dpi": "400",
                "edpi": "708",
                "res": "1920x1080 (16:9)",
                "hz": "360Hz",
                "mouse": "ZOWIE EC2-CW",
                "description": "Робин Кооль — мастер таймингов и позиционной игры."
            }
        ]

    def load_database(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        players = self.get_default_pro_players()
        self.save_database(players)
        return players

    def save_database(self, players):
        self.cached_players = players
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(players, f, indent=2, ensure_ascii=False)

    def get_player_config(self, player_name):
        player = next((p for p in self.cached_players if p.get("name", "").lower() == player_name.lower()), None)
        if not player:
            return None, ""

        slug = re.sub(r'[^a-zA-Z0-9_\-]', '', player_name.lower())
        cache_file = os.path.join(self.cfg_cache_dir, f"{slug}.cfg")

        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8", errors="ignore") as f:
                    return player, f.read()
            except Exception:
                pass

        zip_url = player.get("zip_url")
        raw_cfg = ""
        if zip_url:
            try:
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                req = urllib.request.Request(zip_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, context=ctx, timeout=5) as resp:
                    with zipfile.ZipFile(io.BytesIO(resp.read())) as z:
                        for name in z.namelist():
                            if name.endswith(".cfg") or name.endswith(".txt"):
                                raw_cfg = z.read(name).decode("utf-8", errors="ignore")
                                break
                if raw_cfg:
                    with open(cache_file, "w", encoding="utf-8") as f:
                        f.write(raw_cfg)
            except Exception as e:
                logger.warning(f"Zip download error for {player_name}: {e}")

        if not raw_cfg:
            sens = player.get("sens", "2.0")
            raw_cfg = f"""// {player.get('name')} CS2 Config
fps_max "999"
cl_autohelp "0"
cl_showfps "1"
sensitivity "{sens}"
zoom_sensitivity_ratio "1.0"
viewmodel_fov "68"
viewmodel_offset_x "2.5"
viewmodel_offset_y "0"
viewmodel_offset_z "-1.5"
viewmodel_presetpos "3"
cl_crosshairstyle "4"
cl_crosshairsize "1.5"
cl_crosshairgap "-3"
cl_crosshaircolor "1"
cl_crosshairthickness "1"
cl_crosshairdot "0"
cl_hud_color "1"
cl_hud_radar_scale "0.9"
cl_radar_always_centered "1"
cl_radar_scale "0.4"
"""
        return player, raw_cfg

    def sync_online(self):
        try:
            url = "https://prosettings.net/lists/cs2/"
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, context=ctx, timeout=12) as resp:
                text = resp.read().decode("utf-8", errors="ignore")

            rows = re.findall(r'<tr[^>]*>(.*?)</tr>', text, re.DOTALL)
            parsed = []

            for r in rows:
                p_link = re.search(r'<a href=\"(https://prosettings\.net/players/([^\"]+)/)\"[^>]*>(?:<picture[^>]*>.*?<img[^>]*src=\"([^\"]+)\"[^>]*>)?\s*([^<]+)</a>', r)
                if not p_link:
                    continue
                slug = p_link.group(2)
                name = p_link.group(4).strip()
                team_match = re.search(r'<a href=\"https://prosettings\.net/teams/[^\"]+\"[^>]*>.*?alt=\"([^\"]+)\"', r)
                team = team_match.group(1).strip() if team_match else "Pro Player"
                cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.DOTALL)]

                mouse = cells[3] if len(cells) > 3 else "Gaming Mouse"
                hz = cells[4] if len(cells) > 4 else "240Hz"
                dpi = cells[5] if len(cells) > 5 else "400"
                sens = cells[6] if len(cells) > 6 else "2.0"
                edpi = cells[7] if len(cells) > 7 else "800"
                res = cells[9] if len(cells) > 9 else "1280x960"

                parsed.append({
                    "name": name,
                    "team": team,
                    "role": "Pro Player",
                    "avatar": f"https://prosettings.net/wp-content/uploads/{slug}-30x30-fitcontain-s1.png",
                    "zip_url": f"https://prosettings.net/wp-content/uploads/{slug}.zip",
                    "sens": sens,
                    "dpi": dpi,
                    "edpi": edpi,
                    "res": res,
                    "hz": hz,
                    "mouse": mouse,
                    "description": f"Профессиональный игрок команды {team}."
                })

            if parsed and len(parsed) > 50:
                self.save_database(parsed)
                return {"success": True, "count": len(parsed), "message": f"Синхронизировано {len(parsed)} игроков!"}
        except Exception as e:
            return {"success": False, "message": f"Ошибка: {e}"}

        return {"success": True, "count": len(self.cached_players), "message": "База актуальна"}
