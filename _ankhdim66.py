from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

def brown(p):
    return 90 <= p[0] <= 170 and 30 <= p[1] <= 100 and p[2] < 40

# Best brown-ring centre near each candidate, using the 10x10 outline count.
outline = []
for dy, row in enumerate((
    "...####...",
    ".########.",
    ".##....##.",
    "##......##",
    "##......##",
    "##......##",
    "##......##",
    ".##....##.",
    ".########.",
    "...####...",
)):
    for dx, ch in enumerate(row):
        if ch == "#":
            outline.append((dx, dy))

found = []
for y in range(160, 300):
    for x in range(980, 1160):
        tlx, tly = x - 4, y - 4
        n = 0
        for dx, dy in outline:
            if brown(px[tlx + dx, tly + dy]):
                n += 1
        if n >= 40:
            found.append((x, y, n))

# Keep local maxima.
centres = []
for x, y, n in found:
    if all(n >= m or abs(x - cx) > 3 or abs(y - cy) > 3 for cx, cy, m in found):
        centres.append((x, y, n))
centres.sort(key=lambda c: (c[1], c[0]))
print("brown centres", len(centres))
known = {(r["x"], r["y"]) for r in m.rooms("Ankh-Morpork") if r["kind"] == "circle"}
for x, y, n in centres:
    flag = "HAVE" if any(abs(x - kx) <= 2 and abs(y - ky) <= 2 for kx, ky in known) else "MISS"
    print(flag, x, y, n)

box = (1000, 170, 1140, 310)
crop = img.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, n in centres:
    xx = (x - box[0]) * 4
    yy = (y - box[1]) * 4
    color = (0, 140, 0) if any(abs(x - kx) <= 2 and abs(y - ky) <= 2 for kx, ky in known) else (255, 0, 0)
    draw.rectangle((xx - 4, yy - 4, xx + 4, yy + 4), outline=color)
    draw.text((xx + 5, yy - 8), f"{x},{y}", fill=color)
crop.save(r"C:\mud\_ankh-tump.png")
print("saved")
