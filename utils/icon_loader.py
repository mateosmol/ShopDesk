from io import BytesIO
from pathlib import Path

import cairosvg
from PIL import Image
import customtkinter as ctk

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"


def load_icon(name, size=(22, 22)):
    path = ICON_DIR / f"{name}.svg"
    png_data = cairosvg.svg2png(url=str(path), output_width=size[0] * 2, output_height=size[1] * 2)
    image = Image.open(BytesIO(png_data)).convert("RGBA")
    return ctk.CTkImage(light_image=image, dark_image=image, size=size)
