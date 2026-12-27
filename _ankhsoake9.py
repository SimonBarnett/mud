from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()

def dark_ring(x, y):
    pts = [(x, y-4), (x, y+4), (x-4, y), (x+4, y), (x-3, y-3), (x+3, y-3), (x-3, y+3), (x+3, y+3)]
    return sum(1 for px, py in pts if pix[px, py][0] < 40 and pix[px, py][1] < 40 and pix[px, py][2] < 40)

for y in range(476, 526, 2):
    hits = []
    for x in range(170, 260, 2):
        if dark_ring(x, y) >= 7:
            hits.append(str(x))
    if hits:
        print(y, " ".join(hits))

# add candidate rooms and test snap
rooms = m.rooms("Ankh-Morpork")
for x, y in (
    (186, 494), (200, 494), (214, 494), (228, 494), (242, 494),
    (228, 480), (242, 480),
    (200, 508), (214, 508), (228, 508),
    (214, 522),
):
    if not any(abs(r["x"]-x)<=3 and abs(r["y"]-y)<=3 for r in rooms):
        rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
        print("add", x, y, "ring", dark_ring(x, y), "center", pix[x, y])
m._rooms["Ankh-Morpork"] = rooms
print("south", m.snap("Ankh-Morpork", 214, 480, "south"))
print("east from 214,494", m.snap("Ankh-Morpork", 214, 494, "east"))
print("east from 228,494", m.snap("Ankh-Morpork", 228, 494, "east"))
print("north from 214,494", m.snap("Ankh-Morpork", 214, 494, "north"))
