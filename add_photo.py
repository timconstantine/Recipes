#!/usr/bin/env python3
"""Prepare a recipe photo: python3 add_photo.py PHOTO SLUG (needs Pillow)."""
import sys
from pathlib import Path

from PIL import Image, ImageOps

photo, slug = sys.argv[1:]
out = Path(__file__).resolve().parent / "recipes" / "images" / f"{slug}.jpg"
out.parent.mkdir(exist_ok=True)
with Image.open(photo) as original:
    upright = ImageOps.exif_transpose(original).convert("RGB")
upright.thumbnail((1600, 1600))
# Copy only the pixels, so location and other metadata is never published.
clean = Image.new("RGB", upright.size)
clean.paste(upright)
clean.save(out, quality=85, optimize=True)
print(out)
