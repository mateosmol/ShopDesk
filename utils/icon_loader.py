import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
import customtkinter as ctk

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "assets" / "icons_png"
BRAND_DIR = ROOT / "assets" / "brand"


def _load_encoded_image(path):
    encoded = path.read_text(encoding="ascii").strip()
    return Image.open(BytesIO(base64.b64decode(encoded))).convert("RGBA")


def load_icon(name, size=(22, 22)):
    image = _load_encoded_image(ICON_DIR / f"{name}.png.b64")
    return ctk.CTkImage(light_image=image, dark_image=image, size=size)


def load_brand_icon(size=(39, 39)):
    image = _load_encoded_image(BRAND_DIR / "shopdesk_mark.png.b64")
    return ctk.CTkImage(light_image=image, dark_image=image, size=size)
