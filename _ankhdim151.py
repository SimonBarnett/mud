from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
for y in range(468, 500, 2):
    row = []
    for x in range(790, 830, 2):
        row.append("%02x%02x%02x" % im.getpixel((x, y)))
    print(y, " ".join(row))
