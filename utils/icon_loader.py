import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
import customtkinter as ctk

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons_png"


def load_icon(name, size=(22, 22)):
    encoded_path = ICON_DIR / f"{name}.png.b64"
    encoded = encoded_path.read_text(encoding="ascii").strip()
    image = Image.open(BytesIO(base64.b64decode(encoded))).convert("RGBA")
    return ctk.CTkImage(light_image=image, dark_image=image, size=size)
