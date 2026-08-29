"""
Steam Userdata VCFG Parser and Live Settings Syncer
Accurately updates both Userdata VCFG and Game CFG
"""

import os
import re
import datetime
import logging

logger = logging.getLogger("CS2ConfigPro")

def parse_vcfg_pairs(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        matches = re.findall(r'\"([^\"]+)\"\s+\"([^\"]+)\"', text)
        return {k: v for k, v in matches if k not in ["config", "convars", "bindings", "0"]}
    except Exception as e:
        logger.warning(f"Failed to read vcfg at {path}: {e}")
        return {}

def extract_live_user_settings(userdata_path):
    convars = {}
    binds = {}

    if userdata_path and os.path.exists(userdata_path):
        convars_file = os.path.join(userdata_path, "cs2_user_convars_0_slot0.vcfg")
        keys_file = os.path.join(userdata_path, "cs2_user_keys_0_slot0.vcfg")

        convars = parse_vcfg_pairs(convars_file)
        keys = parse_vcfg_pairs(keys_file)
        for k, v in keys.items():
            if v and v != "<unbound>":
                binds[k] = v

    lines = [
        f"// ===== МОЙ КОНФИГ ИЗ CS2 (Синхронизировано: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}) =====",
        "// Автоматически собрано из внутренних настроек Steam Userdata",
        "",
        "// --- НАСТРОЙКИ СЕНСЫ И ПРИЦЕЛА ---"
    ]

    for k, v in sorted(convars.items()):
        if "crosshair" in k or "sens" in k or "viewmodel" in k or "hud" in k or "radar" in k:
            lines.append(f'{k} "{v}"')

    lines.append("\n// --- ОСТАЛЬНЫЕ КОНВАРЫ И ГРАФИКА ---")
    for k, v in sorted(convars.items()):
        if not ("crosshair" in k or "sens" in k or "viewmodel" in k or "hud" in k or "radar" in k):
            lines.append(f'{k} "{v}"')

    if binds:
        lines.append("\n// --- ТЕКУЩИЕ БИНДЫ КЛАВИАТУРЫ И МЫШИ ---")
        for k, v in sorted(binds.items()):
            lines.append(f'bind "{k}" "{v}"')

    lines.append("\n// ===== КОНЕЦ КОНФИГА =====\n")
    full_content = "\n".join(lines)

    return {
        "success": True,
        "convars_count": len(convars),
        "binds_count": len(binds),
        "convars_dict": convars,
        "binds_dict": binds,
        "content": full_content
    }

def sync_convars_into_userdata(userdata_path, new_convars_dict):
    """
    Directly syncs applied convars into Steam userdata cs2_user_convars_0_slot0.vcfg
    Ensures exact case-insensitive key replacement for sensitivity and crosshair.
    """
    if not userdata_path or not os.path.exists(userdata_path):
        return False

    convars_file = os.path.join(userdata_path, "cs2_user_convars_0_slot0.vcfg")
    if not os.path.exists(convars_file):
        return False

    try:
        with open(convars_file, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        for k, v in new_convars_dict.items():
            k_clean = k.strip().strip('"').lower()
            v_clean = str(v).strip().strip('"').strip(';')
            
            # Exact regex replacement for convar
            pattern = re.compile(rf'(\"{re.escape(k_clean)}\"\s+\")[^\"]+(\")', re.IGNORECASE)
            if pattern.search(text):
                text = pattern.sub(rf'\g<1>{v_clean}\g<2>', text)
            else:
                last_brace = text.rfind('}')
                if last_brace != -1:
                    insert_str = f'\t\t"{k_clean}"\t\t"{v_clean}"\n'
                    text = text[:last_brace] + insert_str + text[last_brace:]

        with open(convars_file, "w", encoding="utf-8") as f:
            f.write(text)
        return True
    except Exception as e:
        logger.warning(f"Failed to sync convars into userdata: {e}")
        return False
