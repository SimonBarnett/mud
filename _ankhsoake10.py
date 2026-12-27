from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    dark = 0
    for dx, dy in pts:
        p = pix[x + dx, y + dy]
        if p[0] < 50 and p[1] < 50 and p[2] < 50:
            dark += 1
    return dark

print("best rings")
found = []
for y in range(482, 530):
    for x in range(190, 250):
        s = score(x, y)
        if s >= 6:
            found.append((s, x, y, pix[x, y]))
# cluster
kept = []
for item in sorted(found, reverse=True):
    if any(abs(item[1] - k[1]) <= 4 and abs(item[2] - k[2]) <= 4 for k in kept):
        continue
    kept.append(item)
for item in sorted(kept, key=lambda t: (t[2], t[1])):
    print(item)
