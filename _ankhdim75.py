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

print("grid")
for y in range(158, 230, 14):
    for x in range(980, 1120, 14):
        n = sum(1 for dx, dy in outline if brown(px[x - 4 + dx, y - 4 + dy]))
        if n >= 36:
            print(x, y, n)
