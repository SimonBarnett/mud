"""Find the Saddlebags link on the open disc containers bar."""
from PIL import Image

img = Image.open(r"C:\mud\_disc-pack.png")
pix = img.load()
hits = []
for y in range(50, 130):
    for x in range(400, 900):
        r, g, b = pix[x, y][:3]
        if g > 140 and r < 120 and b < 120:
            hits.append((x, y))
if not hits:
    raise SystemExit("no green link pixels")
xs = [p[0] for p in hits]
ys = [p[1] for p in hits]
print("GREEN", min(xs), min(ys), max(xs), max(ys), len(hits))
# Rightmost green cluster is Saddlebags.
right = [p for p in hits if p[0] > max(xs) - 90]
print("BAG", min(p[0] for p in right), min(p[1] for p in right), max(p[0] for p in right), max(p[1] for p in right))
print("CLICK", (min(p[0] for p in right) + max(p[0] for p in right)) // 2, (min(p[1] for p in right) + max(p[1] for p in right)) // 2)
