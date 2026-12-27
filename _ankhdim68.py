from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

def black(p):
    return p[0] < 40 and p[1] < 40 and p[2] < 40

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

print("black centres")
found = []
for y in range(240, 330):
    for x in range(1020, 1140):
        n = 0
        for dx, dy in outline:
            if black(px[x - 4 + dx, y - 4 + dy]):
                n += 1
        if n >= 40:
            found.append((x, y, n))

# collapse to best in 4px
kept = []
for x, y, n in sorted(found, key=lambda t: -t[2]):
    if all(abs(x - kx) > 4 or abs(y - ky) > 4 for kx, ky, kn in kept):
        kept.append((x, y, n))
for x, y, n in sorted(kept, key=lambda t: (t[1], t[0])):
    print(x, y, n)

box = (1040, 250, 1130, 330)
crop = img.crop(box).resize(((box[2] - box[0]) * 5, (box[3] - box[1]) * 5), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, n in kept:
    xx = (x - box[0]) * 5
    yy = (y - box[1]) * 5
    draw.rectangle((xx - 4, yy - 4, xx + 4, yy + 4), outline=(255, 0, 0))
    draw.text((xx + 5, yy - 8), f"{x},{y}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-spa5.png")
print("saved", len(kept))
