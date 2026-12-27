from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()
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

def black(p):
    return p[0] < 40 and p[1] < 40 and p[2] < 40

found = []
for y in range(400, 490):
    for x in range(560, 740):
        n = sum(1 for dx, dy in outline if black(px[x - 4 + dx, y - 4 + dy]))
        if n >= 40:
            found.append((n, x, y))
kept = []
for n, x, y in sorted(found, reverse=True):
    if all(abs(x - kx) > 4 or abs(y - ky) > 4 for kx, ky, kn in kept):
        kept.append((x, y, n))
for x, y, n in sorted(kept, key=lambda t: (t[1], t[0])):
    print(x, y, n)
