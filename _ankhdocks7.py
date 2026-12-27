"""Confirm missed AM_Docks lattice rooms and replay the underdock walk."""
from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
pix = img.load()
rooms = m.rooms("AM_Docks")
have = {(r["x"], r["y"]) for r in rooms}

def ring_dark(x, y):
    pts = [
        (x, y - 4), (x, y + 4), (x - 4, y), (x + 4, y),
        (x - 3, y - 3), (x + 3, y - 3), (x - 3, y + 3), (x + 3, y + 3),
    ]
    dark = 0
    blue = 0
    for px, py in pts:
        if not (0 <= px < img.size[0] and 0 <= py < img.size[1]):
            continue
        p = pix[px, py]
        if p[0] < 50 and p[1] < 50 and p[2] < 50:
            dark += 1
        if p[2] > 180 and p[0] < 180:
            blue += 1
    return dark, blue, pix[x, y]

print("lattice holes with a ring")
miss_black = []
miss_blue = []
for y in range(6, 370, 14):
    for x in range(20, 1370, 14):
        if any(abs(x - hx) <= 3 and abs(y - hy) <= 3 for hx, hy in have):
            continue
        dark, blue, inner = ring_dark(x, y)
        if dark >= 6:
            miss_black.append((x, y, inner, dark))
        elif blue >= 6:
            miss_blue.append((x, y, inner, blue))
print("black", len(miss_black))
for item in miss_black:
    print(" B", item)
print("blue", len(miss_blue))
for item in miss_blue:
    print(" W", item)

# inject and snap
extra = miss_black + miss_blue
for x, y, inner, _n in extra:
    rooms.append({"map": "AM_Docks", "x": x, "y": y, "kind": "circle", "color": inner, "name": None, "shop_id": None})
m._rooms["AM_Docks"] = rooms

print("\nSNAP from 62,62")
x, y = 62, 62
walk = ["north", "north", "east", "north", "north", "east", "east", "east", "south", "south",
        "east", "east", "east", "east", "east", "east", "east", "east", "east",
        "south", "south", "west", "west", "west", "west", "west", "west",
        "south", "west", "west", "west", "west", "south", "south", "east", "east", "east"]
for i, direction in enumerate(walk, start=177):
    nxt = m.snap("AM_Docks", x, y, direction)
    if not nxt:
        print("FAIL", i, direction, "from", x, y)
        break
    x, y = nxt["x"], nxt["y"]
    print(f"{i:3} {direction:5} {x:4},{y:3} {nxt.get('color')}")
else:
    print("WALK OK", x, y)
