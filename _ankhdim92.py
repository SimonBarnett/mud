from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (600, 430, 730, 475)
pic = img.crop(box).resize(((box[2] - box[0]) * 8, (box[3] - box[1]) * 8), Image.NEAREST)
pic.save(r"C:\mud\_ankh-sleep6.png")
px = img.load()
print("gray line")
for y in range(430, 475):
    xs = []
    for x in range(600, 730):
        r, g, b = px[x, y]
        if not (r > 245 and g > 245 and b > 245):
            xs.append(x)
    if xs:
        print(y, xs[0], xs[-1], len(xs))
