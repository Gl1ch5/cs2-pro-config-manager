"""
Application Constants and Core Settings
"""

import os

# Critical CS2 commands that matter to players
CRITICAL_COMMANDS_SET = {
    # Mouse & Sens
    "sensitivity", "zoom_sensitivity_ratio", "m_pitch", "m_yaw", "m_customaccel",
    # Crosshair
    "cl_crosshairstyle", "cl_crosshairsize", "cl_crosshairgap", "cl_crosshairthickness",
    "cl_crosshaircolor", "cl_crosshaircolor_r", "cl_crosshaircolor_g", "cl_crosshaircolor_b",
    "cl_crosshairdot", "cl_crosshair_drawoutline", "cl_crosshair_outlinethickness",
    "cl_crosshairalpha", "cl_crosshairusealpha", "cl_crosshair_t", "cl_crosshair_recoil",
    "cl_crosshair_sniper_width", "cl_crosshairgap_useweaponvalue",
    # Viewmodel
    "viewmodel_fov", "viewmodel_offset_x", "viewmodel_offset_y", "viewmodel_offset_z",
    "viewmodel_presetpos", "fov_cs_debug",
    # HUD & Radar
    "hud_scaling", "cl_hud_color", "cl_hud_radar_scale", "cl_radar_always_centered",
    "cl_radar_scale", "cl_radar_icon_scale_min", "cl_radar_rotate", "cl_radar_square_with_scoreboard",
    "cl_showfps", "cl_showloadout", "cl_teamid_overhead_mode", "cl_autohelp",
    # Audio
    "volume", "snd_menumusic_volume", "snd_roundstart_volume", "snd_roundend_volume",
    "snd_mapobjective_volume", "snd_tensecondwarning_volume", "snd_deathcamera_volume",
    "snd_mvp_volume", "voice_modenable", "voice_scale",
    # Video & Performance
    "fps_max", "fps_max_ui", "engine_low_latency_sleep_after_client_tick",
    "r_show_build_info", "r_drawtracers_firstperson"
}

# Ignored internal engine debug commands that clog comparison
IGNORED_DEBUG_PREFIXES = (
    "adsp_", "ai_", "budget_", "cc_", "c_max", "c_min", "cam_", "cl_buywheel_",
    "cl_clanid", "cl_download_demoplayer", "cl_embedded_stream", "cl_ent_",
    "cl_interpolate", "cl_inventory_", "cl_join_advertise", "cl_mainmenu_",
    "cl_mouselook", "cl_observed_bot_crosshair", "cl_observercrosshair",
    "cl_player_ping_mute", "cl_quickinventory", "cl_radial_radio",
    "cl_sanitize_player_names", "cl_scoreboard_", "cl_silencer_mode",
    "cl_sniper_", "cl_spec_", "cl_tablet_", "cl_teamid_", "cl_teammate_",
    "cl_thirdperson", "cl_timeout", "cl_updaterate", "cl_use_opens_buy_menu",
    "closecaption", "commentary", "con_", "dsp_", "econ_", "engine_",
    "gameinstructor_", "hltv_", "host_", "joystick", "lockmove", "mat_queue_",
    "mc_voice", "mm_", "mp_", "net_", "npc_", "option_", "password",
    "playerradio", "r_eyegloss", "r_eyemove", "r_eyeshift", "rate",
    "sc_joystick", "scene_", "sk_", "spec_", "suitvolume", "sv_",
    "sys_", "test_", "texture_", "tv_", "ui_", "vgui_", "voice_caster_",
    "voice_forcemicrecord", "voice_mixer_", "voice_threshold", "vprof_",
    "weapon_", "xbox_"
)
