"""Find AM_Docks circle centres the detector missed."""
from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
pix = img.load()
w, h = img.size
rooms = m.rooms("AM_Docks")
occupied = set()
for r in rooms:
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            occupied.add((r["x"] + dx, r["y"] + dy))

found = []
for y in range(4, h - 4):
    for x in range(4, w - 4):
        if (x, y) in occupied:
            continue
        ring = (
            pix[x, y - 4], pix[x, y + 4], pix[x - 4, y], pix[x + 4, y],
            pix[x - 3, y - 3], pix[x + 3, y - 3], pix[x - 3, y + 3], pix[x + 3, y + 3],
        )
        dark = sum(1 for p in ring if p[0] < 50 and p[1] < 50 and p[2] < 50)
        if dark < 6:
            continue
        found.append((x, y, pix[x, y], dark))

clusters = []
for x, y, inner, dark in found:
    if any(abs(x - cx) <= 3 and abs(y - cy) <= 3 for cx, cy, *_ in clusters):
        continue
    clusters.append((x, y, inner, dark))
print("missed candidates", len(clusters))
for item in clusters:
    print(item)
print("around 76,20", pix[76, 20])
print("detected nearby", [r for r in rooms if abs(r["x"] - 76) <= 8 and abs(r["y"] - 20) <= 8])
