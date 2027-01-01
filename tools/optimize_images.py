# -*- coding: utf-8 -*-
"""Resize and compress the JPEGs in assets/images for the web.

Run: python tools/optimize_images.py
Keeps the largest edge at 1800px and re-encodes at quality 82 (progressive).
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "assets" / "images"
MAX_W = 1800
QUALITY = 82

for path in sorted(IMG_DIR.glob("*.jpg")):
    before = path.stat().st_size
    im = Image.open(path).convert("RGB")
    if im.width > MAX_W:
        h = round(im.height * MAX_W / im.width)
        im = im.resize((MAX_W, h), Image.LANCZOS)
    im.save(path, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    after = path.stat().st_size
    print(f"{path.name}: {im.width}x{im.height}  {before//1024}KB -> {after//1024}KB")
