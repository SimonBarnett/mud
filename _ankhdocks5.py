"""List AM_Docks rooms around the northwest underdock and test snap replay."""
from PIL import Image
import daftjunk_minimap as m

rooms = m.rooms("AM_Docks")
print("rooms y<=40 or x<=90")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if r["y"] <= 40 or r["x"] <= 90:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('color')}")

img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
pix = img.load()
print("\npixel samples")
for y in range(0, 50, 2):
    row = []
    for x in range(50, 130, 2):
        p = pix[x, y]
        if p[0] < 40 and p[1] < 40 and p[2] < 40:
            row.append("#")
        elif p[2] > 180 and p[0] < 180:
            row.append("~")
        elif p[0] > 240 and p[1] > 240 and p[2] > 240:
            row.append(".")
        else:
            row.append("+")
    print(f"{y:3} {''.join(row)}")

print("\nSNAP replay")
starts = [(62, 48), (62, 62), (76, 90), (62, 34), (76, 34), (104, 34)]
walk = ["north", "north", "east", "north", "north", "east", "east", "east", "south", "south"]
for start in starts:
    x, y = start
    print("START", start)
    ok = True
    for direction in walk:
        nxt = m.snap("AM_Docks", x, y, direction)
        if not nxt:
            print("  FAIL", direction, "from", x, y)
            ok = False
            break
        x, y = nxt["x"], nxt["y"]
        print(f"  {direction:5} -> {x},{y} {nxt.get('color')} {nxt.get('kind')}")
    print("  ", "OK" if ok else "STOP", "end", x, y)
