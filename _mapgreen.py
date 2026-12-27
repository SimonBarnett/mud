from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 30 and p[1] < 30 and p[2] < 30:
        return "#"
    return "C"

# Hide Park is upper left-center. Find a green circle.
for y in range(300, 450):
    for x in range(200, 450):
        p = pix[x, y]
        if p in ((0, 132, 0), (0, 255, 0), (0, 128, 0)):
            print("green", x, y, p)
            for yy in range(y - 2, y + 12):
                row = []
                for xx in range(x - 2, x + 12):
                    q = pix[xx, yy]
                    row.append(ch(q) if q[1] < 200 or q[0] > 40 else "G")
                print(f"{yy:4d} {''.join(ch(pix[xx, yy]) for xx in range(x-2, x+12))}  {pix[x, y]}")
            raise SystemExit
print("none")
