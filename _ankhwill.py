import re
from pathlib import Path
from PIL import Image, ImageDraw
import daftjunk_minimap as m

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
plain = plain.replace("39;49m", "")
# last few room blocks
idx = plain.rfind(">> 'south'")
print("LAST SOUTH AT", idx)
print(plain[idx:idx+1800])
print("==== PREV ====")
idx2 = plain.rfind(">> 'south'", 0, idx)
print(plain[idx2:idx2+1600])

src = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (790, 490, 940, 710)
crop = src.crop(box).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
rooms = [r for r in m.rooms("Ankh-Morpork") if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]]
for r in rooms:
    px = (r["x"] - box[0]) * 4
    py = (r["y"] - box[1]) * 4
    color = (255, 0, 0) if r["kind"] == "circle" else (0, 128, 255)
    draw.rectangle((px-3, py-3, px+3, py+3), outline=color)
    draw.text((px+4, py-6), f"{r['x']},{r['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-willows-rooms.png")
print("rooms", len(rooms))
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name') or ''}")
