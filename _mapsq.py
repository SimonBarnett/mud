from PIL import Image
from collections import Counter

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 30 and p[1] < 30 and p[2] < 30:
        return "#"
    return "C"

def dump(path, x0, y0, w=16, h=16):
    im = Image.open(path).convert("RGB")
    pix = im.load()
    print("DUMP", path, x0, y0)
    for y in range(y0, y0 + h):
        cols = []
        chars = []
        for x in range(x0, x0 + w):
            p = pix[x, y]
            chars.append(ch(p))
            cols.append(p)
        print(f"{y:4d} {''.join(chars)}")

# house brown near Filigree curry? search brown pixel
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()
print("brown search")
for y in range(820, 900):
    for x in range(640, 760):
        if pix[x, y] == (132, 66, 0):
            print("brown", x, y)
            dump(r"C:\mud\daftjunk\Ankh-Morpork.png", x - 2, y - 2, 14, 14)
            raise SystemExit
