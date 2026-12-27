from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

def brown(p):
    return 80 <= p[0] <= 180 and 20 <= p[1] <= 110 and p[2] < 50

cands = []
for y in range(150, 300, 1):
    for x in range(980, 1140, 1):
        b = 0
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                if abs(dx) >= 4 or abs(dy) >= 4:
                    if brown(px[x + dx, y + dy]):
                        b += 1
        if b >= 28:
            cands.append((b, x, y))

kept = []
for b, x, y in sorted(cands, reverse=True):
    if all(abs(x - kx) > 6 or abs(y - ky) > 6 for kx, ky, kb in kept):
        kept.append((x, y, b))
kept.sort(key=lambda t: (t[1], t[0]))
print("centres", len(kept))
for x, y, b in kept:
    print(x, y, b)

# connections among kept, plus street 1068,298 and 1082,298
pts = [(x, y) for x, y, b in kept] + [(1068, 298), (1082, 298), (1096, 298)]
print("links")
for i, (x, y) in enumerate(pts):
    for x2, y2 in pts[i + 1 :]:
        dx, dy = x2 - x, y2 - y
        dist = (dx * dx + dy * dy) ** 0.5
        if not (10 <= dist <= 46):
            continue
        steps = max(1, int(dist))
        hit = 0
        for s in range(5, steps - 4):
            sx = int(round(x + dx * s / steps))
            sy = int(round(y + dy * s / steps))
            p = px[sx, sy]
            if brown(p) or (p[0] < 40 and p[1] < 40 and p[2] < 40):
                hit += 1
        if hit >= 2:
            print(f"{x},{y} -- {x2},{y2} d={dist:.1f} hit={hit}")

box = (1000, 150, 1140, 310)
crop = img.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, b in kept:
    xx = (x - box[0]) * 4
    yy = (y - box[1]) * 4
    draw.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), outline=(255, 0, 0))
    draw.text((xx + 6, yy - 7), f"{x},{y}", fill=(160, 0, 0))
crop.save(r"C:\mud\_ankh-tump2.png")
