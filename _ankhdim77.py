from PIL import Image
import daftjunk_minimap as m
import disc_db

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

for x, y in ((1040, 186), (1026, 186), (1040, 172), (1026, 172), (1040, 200)):
    n = sum(1 for dx, dy in outline if brown(px[x - 4 + dx, y - 4 + dy]))
    print("score", x, y, n)

steps = disc_db.load_route("Ankh")
x, y = 1068, 256
for i in range(493, min(len(steps), 520)):
    direction = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(i + 1, direction, "from", x, y, "->", None if not nxt else (nxt["x"], nxt["y"], nxt["kind"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
