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

def brown(p):
    return 80 <= p[0] <= 180 and 20 <= p[1] <= 110 and p[2] < 50

for y in range(158, 270, 14):
    row = []
    for x in range(984, 1130, 14):
        n = sum(1 for dx, dy in outline if brown(px[x - 4 + dx, y - 4 + dy]))
        if n >= 32:
            row.append(f"{x},{y}:{n}")
    if row:
        print(" ".join(row))
