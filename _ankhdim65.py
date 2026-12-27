from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Tight crop of Spa Lane from the Hopesprings junction up to the Tump.
box = (1036, 248, 1100, 320)
crop = img.crop(box).resize(((box[2] - box[0]) * 8, (box[3] - box[1]) * 8), Image.NEAREST)
draw = ImageDraw.Draw(crop)
# grid every 2 map pixels, labelled every 14
for x in range(box[0], box[2], 2):
    xx = (x - box[0]) * 8
    draw.line((xx, 0, xx, crop.size[1]), fill=(220, 220, 220))
for y in range(box[1], box[3], 2):
    yy = (y - box[1]) * 8
    draw.line((0, yy, crop.size[0], yy), fill=(220, 220, 220))
for x in range(box[0], box[2], 14):
    xx = (x - box[0]) * 8
    draw.text((xx + 1, 1), str(x), fill=(200, 0, 0))
for y in range(box[1], box[3], 14):
    yy = (y - box[1]) * 8
    draw.text((1, yy + 1), str(y), fill=(0, 0, 180))
crop.save(r"C:\mud\_ankh-spa4.png")
print("saved")

px = img.load()
print("black runs")
for y in range(250, 320):
    xs = [x for x in range(1036, 1100) if px[x, y][0] < 40 and px[x, y][1] < 40 and px[x, y][2] < 40]
    if xs:
        print(y, xs)
