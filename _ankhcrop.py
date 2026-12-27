from pathlib import Path
from PIL import Image, ImageDraw

src = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
points = [
    (816, 465, "465"),
    (816, 480, "480"),
    (816, 494, "494"),
    (816, 508, "508"),
    (858, 564, "564"),
    (914, 620, "620"),
    (922, 645, "645"),
]
# wide crop covering Maudlin to Willows
box = (740, 430, 1040, 720)
crop = src.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, label in points:
    px = (x - box[0]) * 3
    py = (y - box[1]) * 3
    draw.ellipse((px - 6, py - 6, px + 6, py + 6), outline=(255, 0, 0), width=2)
    draw.text((px + 8, py - 8), label, fill=(255, 0, 0))
out = Path(r"C:\mud\_ankh-willows-check.png")
crop.save(out)
print(out, crop.size)

# also list nearby detected rooms
import daftjunk_minimap as m
rooms = m.rooms("Ankh-Morpork")
near = [r for r in rooms if 760 <= r["x"] <= 1000 and 450 <= r["y"] <= 700]
near.sort(key=lambda r: (r["y"], r["x"]))
for r in near:
    print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name') or ''}")
