"""Crop official Quow maps at the confirmed room pixels."""
from pathlib import Path

from PIL import Image, ImageDraw

import quow_map

quow_map.load()
spots = (
    (13, 135, 105, "hq"),
    (1, 914, 858, "gate"),
    (1, 953, 878, "bank"),
    (1, 978, 807, "vault"),
    (1, 760, 813, "filigree"),
)
out = Path(r"C:\mud\daftjunk\quow")
for map_id, x, y, name in spots:
    image = Image.open(quow_map.image_path(map_id)).convert("RGB")
    half = 63
    left = max(0, min(image.size[0] - 126, x - half))
    top = max(0, min(image.size[1] - 126, y - half))
    crop = image.crop((left, top, left + 126, top + 126))
    draw = ImageDraw.Draw(crop)
    cx, cy = x - left, y - top
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), outline=(220, 20, 20), width=2)
    path = out / f"mark-{name}.png"
    crop.save(path)
    print(name, path, image.size)
