"""
Config Parser, Categorizer, and Smart Diff Engine
"""

import re
from core.constants import CRITICAL_COMMANDS_SET, IGNORED_DEBUG_PREFIXES

def parse_cfg_to_clean_dict(cfg_text):
    """
    Parses CFG into key -> value pairs.
    Handles binds: bind "key" "action" -> 'bind key': 'action'
    Filters out legacy engine debug convars.
    """
    kv = {}
    for line in cfg_text.splitlines():
        clean = line.strip()
        if not clean or clean.startswith("//"):
            continue

        m_bind = re.match(r'bind\s+[\"\']?([^\s\"\']+)[\"\']?\s+[\"\']?(.+?)[\"\']?\s*$', clean, re.IGNORECASE)
        if m_bind:
            key_name = m_bind.group(1).lower().strip('"')
            action = m_bind.group(2).strip().strip('"').strip(';')
            if action and action != "<unbound>":
                kv[f"bind {key_name}"] = action
            continue

        parts = clean.split(maxsplit=1)
        if len(parts) == 2:
            cmd = parts[0].strip().strip('"').lower()
            val = parts[1].strip().strip('"').strip(';')

            if cmd.startswith(IGNORED_DEBUG_PREFIXES) and cmd not in CRITICAL_COMMANDS_SET:
                continue

            if val.lower() == "true":
                val = "1"
            elif val.lower() == "false":
                val = "0"

            kv[cmd] = val

    return kv

def categorize_cfg_text(cfg_text):
    categories = {
        "crosshair": [],
        "viewmodel": [],
        "sensitivity": [],
        "hud_radar": [],
        "binds": [],
        "audio": [],
        "video_fps": [],
        "other": []
    }
    for line in cfg_text.splitlines():
        clean = line.strip()
        if not clean or clean.startswith("//"):
            continue
        lower = clean.lower()
        if lower.startswith(("cl_crosshair", "crosshair", "apply_crosshair_code")):
            categories["crosshair"].append(clean)
        elif lower.startswith(("viewmodel_", "fov_cs_debug")):
            categories["viewmodel"].append(clean)
        elif lower.startswith(("sensitivity", "zoom_sensitivity_ratio", "m_pitch", "m_yaw", "m_customaccel")):
            categories["sensitivity"].append(clean)
        elif lower.startswith(("cl_hud_", "cl_radar_", "hud_", "cl_teammate_colors_show", "cl_color", "cl_drawhud")):
            categories["hud_radar"].append(clean)
        elif lower.startswith(("bind", "unbind", "alias", "+", "-")):
            categories["binds"].append(clean)
        elif lower.startswith(("volume", "snd_", "voice_")):
            categories["audio"].append(clean)
        elif lower.startswith(("fps_max", "r_", "mat_", "engine_no_focus_sleep")):
            categories["video_fps"].append(clean)
        else:
            categories["other"].append(clean)
    return categories

def get_category_for_command(cmd):
    if cmd.startswith("bind "):
        return "binds"
    if "crosshair" in cmd:
        return "crosshair"
    if "viewmodel" in cmd or "fov" in cmd:
        return "viewmodel"
    if "sens" in cmd or "m_pitch" in cmd or "m_yaw" in cmd:
        return "sens"
    if "hud" in cmd or "radar" in cmd or "showfps" in cmd or "teamid" in cmd:
        return "hud"
    if "fps_max" in cmd or "r_" in cmd or "engine_" in cmd:
        return "video"
    return "other"

def run_smart_diff(user_cfg_text, player_cfg_text, category_filter="all"):
    player_kv = parse_cfg_to_clean_dict(player_cfg_text)
    current_kv = parse_cfg_to_clean_dict(user_cfg_text)

    diffs = []
    def sort_priority(item):
        cmd = item[0]
        if cmd in CRITICAL_COMMANDS_SET:
            return (0, cmd)
        if cmd.startswith("bind "):
            return (1, cmd)
        return (2, cmd)

    sorted_player_cmds = sorted(player_kv.items(), key=sort_priority)

    for cmd, p_val in sorted_player_cmds:
        cat = get_category_for_command(cmd)
        if category_filter != "all" and cat != category_filter:
            continue

        u_val = current_kv.get(cmd)
        display_cmd = f"Бинд [{cmd.replace('bind ', '').upper()}]" if cmd.startswith("bind ") else cmd

        if u_val is None:
            if cmd in CRITICAL_COMMANDS_SET or cmd.startswith("bind ") or "crosshair" in cmd or "viewmodel" in cmd:
                diffs.append({
                    "command": display_cmd,
                    "raw_cmd": cmd,
                    "category": cat,
                    "status": "new",
                    "player_val": p_val,
                    "user_val": "(по умолчанию)"
                })
        else:
            if u_val.lower().strip() != p_val.lower().strip():
                diffs.append({
                    "command": display_cmd,
                    "raw_cmd": cmd,
                    "category": cat,
                    "status": "changed",
                    "player_val": p_val,
                    "user_val": u_val
                })

    return diffs
