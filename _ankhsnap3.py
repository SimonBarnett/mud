from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()
rooms = m.rooms("Ankh-Morpork")

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    return sum(1 for dx, dy in pts if pix[x+dx, y+dy][0] < 50 and pix[x+dx, y+dy][1] < 50 and pix[x+dx, y+dy][2] < 50)

kept = []
for y in range(420, 470):
    for x in range(240, 360):
        if score(x, y) < 7:
            continue
        if any(abs(x-r["x"]) <= 4 and abs(y-r["y"]) <= 4 for r in rooms):
            continue
        if any(abs(x-kx) <= 4 and abs(y-ky) <= 4 for kx, ky in kept):
            continue
        kept.append((x, y))
print("missing", kept)
for x, y in kept:
    rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
m._rooms["Ankh-Morpork"] = rooms
x, y = 242, 452
for direction in ("east", "east", "east", "south", "north"):
    nxt = m.snap("Ankh-Morpork", x, y, direction)
    print(direction, None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
