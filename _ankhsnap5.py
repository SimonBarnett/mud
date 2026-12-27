from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()
print("sketch x 236-320")
for y in range(440, 470):
    row = []
    for x in range(236, 321):
        p = pix[x, y]
        if p[0] < 40 and p[1] < 40 and p[2] < 40:
            row.append("#")
        elif p[2] > 180 and p[0] < 180:
            row.append("~")
        elif min(p) > 240:
            row.append(".")
        else:
            row.append("+")
    print(f"{y:3} {''.join(row)}")
