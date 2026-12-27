from PIL import Image

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 30 and p[1] < 30 and p[2] < 30:
        return "#"
    return "C"

# Genua watch house inset is bottom-left of the map image. Find brown cluster.
im = Image.open(r"C:\mud\daftjunk\Genua.png").convert("RGB")
pix = im.load()
w, h = im.size
print("genua", w, h)
found = None
for y in range(h - 80, h - 10):
    for x in range(10, 120):
        p = pix[x, y]
        if p[0] > 80 and p[1] < 90 and p[2] < 40 and p != (132, 66, 0):
            found = (x, y, p)
            break
        if p == (132, 66, 0):
            found = (x, y, p)
            break
    if found:
        break
print("found", found)
if found:
    x, y, p = found
    for yy in range(y - 2, y + 16):
        print(f"{yy:4d} {''.join(ch(pix[xx, yy]) for xx in range(x - 2, x + 20))}")

# AM cruets inset bottom right
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()
print("\nAM bottom right brown")
found = None
for y in range(1100, 1240):
    for x in range(1150, 1340):
        if pix[x, y] == (132, 66, 0):
            found = (x, y)
            break
    if found:
        break
print("found", found)
if found:
    x, y = found
    for yy in range(y - 1, y + 18):
        print(f"{yy:4d} {''.join(ch(pix[xx, yy]) for xx in range(x - 1, x + 24))}")
