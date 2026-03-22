import json
import os
from src.reminder import Reminder

CONFIG_PATH = "data/config.json"
DEFAULT_VOLUME = 1.0
DEFAULT_SHOW_INSTRUCTIONS = True
DEFAULT_WIDGET_POS = [20, 20]

PROFILES = {
    "5_upper": {
        "name": "5 позиция (верх)",
        "reminders": [
            Reminder("Стак (5 сек предупр.)", 60, 53, "", line="верх", side="any", enabled=False, advance_notice=5, min_start=1),
            Reminder("Отвод", 60, 18, "", line="верх", side="any", enabled=False, advance_notice=3, min_start=1),
            Reminder("Руна", 120, 0, "", line="any", side="any", enabled=False, advance_notice=10, min_start=2)
        ]
    },
    "5_lower": {
        "name": "5 позиция (низ)",
        "reminders": [
            Reminder("Стак (5 сек предупр.)", 60, 53, "", line="низ", side="any", enabled=False, advance_notice=5, min_start=1),
            Reminder("Отвод", 60, 18, "", line="низ", side="any", enabled=False, advance_notice=3, min_start=1),
            Reminder("Руна", 120, 0, "", line="any", side="any", enabled=False, advance_notice=10, min_start=2)
        ]
    },
    "4_upper": {
        "name": "4 позиция (верх)",
        "reminders": [
            Reminder("Стак (5 сек предупр.)", 60, 53, "", line="верх", side="any", enabled=False, advance_notice=5, min_start=1),
            Reminder("Отвод", 60, 18, "", line="верх", side="any", enabled=False, advance_notice=3, min_start=1),
            Reminder("Руна", 120, 0, "", line="any", side="any", enabled=False, advance_notice=10, min_start=2)
        ]
    },
    "4_lower": {
        "name": "4 позиция (низ)",
        "reminders": [
            Reminder("Стак (5 сек предупр.)", 60, 53, "", line="низ", side="any", enabled=False, advance_notice=5, min_start=1),
            Reminder("Отвод", 60, 18, "", line="низ", side="any", enabled=False, advance_notice=3, min_start=1),
            Reminder("Руна", 120, 0, "", line="any", side="any", enabled=False, advance_notice=10, min_start=2)
        ]
    }
}

def load_config():
    if not os.path.exists(CONFIG_PATH):
        return PROFILES, DEFAULT_VOLUME, DEFAULT_SHOW_INSTRUCTIONS, DEFAULT_WIDGET_POS
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        saved_profiles = data.get("profiles", {})
        volume = data.get("volume", DEFAULT_VOLUME)
        show_instructions = data.get("show_instructions", DEFAULT_SHOW_INSTRUCTIONS)
        widget_pos = data.get("widget_position", DEFAULT_WIDGET_POS)

        for key, profile in PROFILES.items():
            if key in saved_profiles:
                saved_reminders = saved_profiles[key].get("reminders", [])
                for idx, saved_rem in enumerate(saved_reminders):
                    if idx < len(profile["reminders"]):
                        profile["reminders"][idx].sound_path = saved_rem.get("sound_path", "")
                        profile["reminders"][idx].enabled = saved_rem.get("enabled", False)
                        if "offset" in saved_rem:
                            profile["reminders"][idx].offset = saved_rem["offset"]
        return PROFILES, volume, show_instructions, widget_pos
    except Exception as e:
        print(f"Config load error: {e}")
        return PROFILES, DEFAULT_VOLUME, DEFAULT_SHOW_INSTRUCTIONS, DEFAULT_WIDGET_POS

def save_config(profiles, volume, show_instructions, widget_pos):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    saved_profiles = {}
    for key, profile in profiles.items():
        saved_profiles[key] = {
            "name": profile["name"],
            "reminders": [r.to_dict() for r in profile["reminders"]]
        }
    data = {
        "profiles": saved_profiles,
        "volume": volume,
        "show_instructions": show_instructions,
        "widget_position": widget_pos
    }
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Config save error: {e}")
        return False