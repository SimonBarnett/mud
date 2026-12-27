from PIL import Image
from collections import Counter

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 30 and p[1] < 30 and p[2] < 30:
        return "#"
    return "C"

def dump(path, x0, y0, w=14, h=14):
    im = Image.open(path).convert("RGB")
    pix = im.load()
    print("DUMP", path, x0, y0)
    for y in range(y0, y0 + h):
        print(f"{y:4d} {''.join(ch(pix[x, y]) for x in range(x0, x0 + w))}")

dump(r"C:\mud\daftjunk\Ankh-Morpork.png", 628, 796)

# Find a clean ##....## whose rows above/below match a circle, on each map
maps = [
    "Ankh-Morpork",
    "Bes_Pelargic",
    "Djelibeybi",
    "Ramtops",
    "Genua",
    "Sto_Lat",
]
for name in maps:
    im = Image.open(rf"C:\mud\daftjunk\{name}.png").convert("RGB")
    pix = im.load()
    w, h = im.size
    found = 0
    print("\n====", name, w, h)
    for y in range(20, h - 20):
        for x in range(20, w - 20):
            # look for interior white with pattern ##......## on this row? 
            # circle mid: ##......## and row above ##....##
            if not (pix[x, y][0] < 30 and pix[x + 1, y][0] < 30):
                continue
            if not all(pix[x + d, y][0] > 250 for d in range(2, 8)):
                continue
            if not (pix[x + 8, y][0] < 30 and pix[x + 9, y][0] < 30):
                continue
            # row above should be .##....##. or ##....##
            above = "".join(ch(pix[x + d, y - 1]) for d in range(0, 10))
            below = "".join(ch(pix[x + d, y + 1]) for d in range(0, 10))
            if above.count("#") >= 4 and below.count("#") >= 4:
                print("hit", x, y)
                dump(rf"C:\mud\daftjunk\{name}.png", x - 1, y - 5, 12, 12)
                found = 1
                break
        if found:
            break
    if not found:
        print("no circle hit")

# square colors: count 8x8 blocks that are mostly one nonwhite color with a dark icon
print("\nshop colors sample AM")
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()
# known shop 1121,712
cols = Counter(pix[x, y] for y in range(712, 720) for x in range(1121, 1129))
print(cols)
