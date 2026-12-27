from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()
for y in range(0, 36):
    row = []
    for x in range(700, 750):
        p = pix[x, y]
        row.append("#" if p[0] < 40 and p[1] < 40 and p[2] < 40 else ("." if min(p) > 240 else "+"))
    print(f"{y:2} {''.join(row)}")
