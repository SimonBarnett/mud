from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 20 and p[1] < 20 and p[2] < 20:
        return "#"
    if p == (132, 132, 132):
        return "g"
    return "C"

# Find ##....## on row 800 in the printed band, absolute x
for x in range(620, 760):
    if pix[x, 800] == (0, 0, 0) and pix[x + 1, 800] == (0, 0, 0) and pix[x + 2, 800][0] > 250:
        # candidate left edge
        print("edge", x)
        for y in range(796, 810):
            print(f"{y:4d} {''.join(ch(pix[x + dx, y]) for dx in range(-1, 12))}")
        print("---")
        break

# shop square near Scoonwinkle 1121,712
print("SHOP")
for y in range(708, 724):
    print(f"{y:4d} {''.join(ch(pix[x, y]) for x in range(1116, 1134))}")

# green park circle? search a green outline
print("looking for green ring")
for y in range(400, 500):
    for x in range(400, 700):
        if pix[x, y] == (0, 132, 0) or pix[x, y] == (0, 255, 0):
            print("green", x, y, pix[x, y])
            for yy in range(y - 1, y + 12):
                print(f"{yy:4d} {''.join(ch(pix[xx, yy]) for xx in range(x - 1, x + 12))}")
            raise SystemExit
