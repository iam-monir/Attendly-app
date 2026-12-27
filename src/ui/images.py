"""Loads your own photos from assets/images/ and prepares them so any size fits its slot."""
import base64
import io
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

ASSET_DIR = Path(__file__).resolve().parents[2] / "assets"
IMAGE_DIRS = (ASSET_DIR / "images", ASSET_DIR)
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def _find(name):
    for image_dir in IMAGE_DIRS:
        for ext in EXTENSIONS:
            path = image_dir / f"{name}{ext}"
            if path.exists():
                return path
    return None


@st.cache_data(show_spinner=False)
def _data_uri(path, modified, max_side):
    """Fix phone rotation, flatten transparency, shrink big photos and return an inline data URI."""
    img = ImageOps.exif_transpose(Image.open(path))
    if img.mode in ("RGBA", "LA", "P"):
        rgba = img.convert("RGBA")
        flat = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        flat.alpha_composite(rgba)
        img = flat
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def photo(name, css_class, alt, focus="50% 30%", max_side=900):
    """Returns an <img> for assets/<name> or assets/images/<name>, or "" if missing.

    focus is the CSS object-position: the part of the photo kept when it has to be cropped
    ("50% 20%" keeps the upper middle, which suits faces)."""
    path = _find(name)
    if not path:
        return ""
    uri = _data_uri(str(path), path.stat().st_mtime, max_side)  # modified time refreshes the cache when you swap a photo
    return f'<img class="{css_class}" src="{uri}" alt="{alt}" style="object-position:{focus}">'
