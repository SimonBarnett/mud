from PIL import Image
import daftjunk_rooms as rooms

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Search the Spa Lane stretch north of 1054,256 for circle-like rings the detector skipped.
px = img.load()
w, h = img.size

def ring_score(cx, cy):
    # Sample the known 10x10 circle outline around a candidate centre.
    # Centre of a 10x10 glyph is between pixels; stored centres are often odd.
    hits = 0
    total = 0
    dark = 0
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            x, y = cx + dx, cy + dy
            if not (0 <= x < w and 0 <= y < h):
                continue
            r, g, b = px[x, y]
            edge = abs(dx) >= 4 or abs(dy) >= 4
            if edge:
                total += 1
                if r < 40 and g < 40 and b < 40:
                    hits += 1
                    dark += 1
    return hits, total

print("dark ring scan")
for cy in range(170, 256, 2):
    for cx in range(1020, 1100, 2):
        hits, total = ring_score(cx, cy)
        if hits >= 18:
            print(cx, cy, hits, total)

print("pixel rows y 180-250 x 1030-1080, black-ish")
for y in range(180, 256):
    marks = []
    for x in range(1030, 1085):
        r, g, b = px[x, y]
        if r < 50 and g < 50 and b < 50:
            marks.append(x)
    if marks:
        print(y, marks)
