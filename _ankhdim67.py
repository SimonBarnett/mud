from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

centres = [
    (1040, 256), (1054, 256), (1068, 256), (1082, 256), (1096, 256), (1110, 256),
    (1012, 242), (1026, 242), (1040, 242), (1054, 242), (1068, 242), (1082, 242), (1096, 242),
    (998, 228), (1012, 228), (1026, 228), (1040, 228), (1054, 228), (1068, 228), (1082, 228), (1096, 228),
    (984, 214), (1040, 214), (1054, 214), (1068, 214), (1082, 214),
    (1026, 200), (1040, 200), (1054, 200), (1068, 200), (1082, 200),
    (1082, 298), (1096, 298), (1096, 284), (1110, 284),
]

def brown(p):
    return 80 <= p[0] <= 180 and 20 <= p[1] <= 110 and p[2] < 50

def black(p):
    return p[0] < 40 and p[1] < 40 and p[2] < 40

print("centre outline scores")
for x, y in centres:
    b = k = 0
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            if abs(dx) < 4 and abs(dy) < 4:
                continue
            p = px[x + dx, y + dy]
            if brown(p):
                b += 1
            elif black(p):
                k += 1
    if b >= 8 or k >= 8:
        print(x, y, "brown", b, "black", k)

print("links")
pts = []
for x, y in centres:
    b = sum(
        1
        for dy in range(-5, 6)
        for dx in range(-5, 6)
        if (abs(dx) >= 4 or abs(dy) >= 4) and brown(px[x + dx, y + dy])
    )
    if b >= 8:
        pts.append((x, y))

for i, (x, y) in enumerate(pts):
    for x2, y2 in pts[i + 1 :]:
        dx, dy = x2 - x, y2 - y
        dist = (dx * dx + dy * dy) ** 0.5
        if dist > 50 or dist < 8:
            continue
        # sample the segment for brown connector pixels
        steps = int(dist)
        hit = 0
        for s in range(6, steps - 5):
            sx = int(round(x + dx * s / steps))
            sy = int(round(y + dy * s / steps))
            if brown(px[sx, sy]) or black(px[sx, sy]):
                hit += 1
        if hit >= max(2, (steps - 10) // 2):
            print(f"{x},{y} -- {x2},{y2} dist {dist:.1f} hit {hit}")
