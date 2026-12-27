"""Inspect underdocks rooms and AM_Docks glyph layout. No game commands."""
from PIL import Image, ImageDraw

import daftjunk_minimap as m
import hunt_loop as h

text = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
idx = text.rfind(">> 'down'")
print("LAST DOWN", idx)
print(text[idx : idx + 2200])
print("===== CURRENT TAIL =====")
print(text[-1800:])

rooms = m.rooms("AM_Docks")
black = [r for r in rooms if r.get("color") == (0, 0, 0)]
grey = [r for r in rooms if r.get("color") == (132, 132, 132)]
olive = [r for r in rooms if r.get("color") == (132, 132, 66)]
blue = [r for r in rooms if r.get("color") == (132, 181, 255)]
print("BLACK", len(black), "GREY", len(grey), "OLIVE", len(olive), "BLUE", len(blue))
print("BLACK PTS")
for r in sorted(black, key=lambda r: (r["y"], r["x"])):
    print(f"  {r['x']:4} {r['y']:4} {r['kind']}")

img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
draw = ImageDraw.Draw(img)
for r in black:
    x, y = r["x"], r["y"]
    draw.rectangle((x - 6, y - 6, x + 6, y + 6), outline=(255, 0, 0))
img.crop((0, 0, 520, 378)).save(r"C:\mud\_am-docks-black.png")
print("WROTE black overlay")
