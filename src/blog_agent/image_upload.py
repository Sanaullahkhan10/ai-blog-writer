# image_upload.py - uploaded image ko PNG mein badal kar save karta hai
from pathlib import Path

from PIL import Image


def save_as_png(file_obj, dest_path):
    # jpg/webp/png kuch bhi aaye, PNG mein badlo (diagrams ke liye RGB kaafi hai)
    image = Image.open(file_obj)
    image = image.convert("RGB")
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, "PNG")
