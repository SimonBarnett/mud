"""Print gold-border rows for the disc hover buttons."""
from PIL import Image

img = Image.open(r"C:\mud\_disc-pack.png")
pix = img.load()
for y in range(0, 260):
    gold = 0
    xs = []
    for x in range(1110, 1200):
        r, g, b = pix[x, y][:3]
        if r > 160 and g > 130 and b < 130:
            gold += 1
            xs.append(x)
    if gold:
        print(y, gold, min(xs), max(xs))
