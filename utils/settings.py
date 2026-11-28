import json
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parent.parent / "settings.json"

DEFAULT_SETTINGS = {
    "store_name": "Універсальний магазин",
    "low_stock_threshold": 5,
    "receipt_footer": "Дякуємо за покупку!"
}


def load_settings():
    settings = DEFAULT_SETTINGS.copy()
    if SETTINGS_PATH.exists():
        try:
            saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                settings.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return settings


def save_settings(settings):
    validated = DEFAULT_SETTINGS.copy()
    validated["store_name"] = str(settings.get("store_name", "")).strip() or DEFAULT_SETTINGS["store_name"]
    validated["receipt_footer"] = str(settings.get("receipt_footer", "")).strip()
    threshold = int(settings.get("low_stock_threshold", 5))
    if not 0 <= threshold <= 100000:
        raise ValueError("Поріг залишку має бути від 0 до 100000.")
    validated["low_stock_threshold"] = threshold
    SETTINGS_PATH.write_text(
        json.dumps(validated, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )
    return validated
