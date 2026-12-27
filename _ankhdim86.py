from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (590, 410, 730, 480)
pic = img.crop(box).resize(((box[2] - box[0]) * 6, (box[3] - box[1]) * 6), Image.NEAREST)
draw = ImageDraw.Draw(pic)
for x in range(box[0], box[2], 14):
    xx = (x - box[0]) * 6
    draw.line((xx, 0, xx, pic.size[1]), fill=(210, 210, 210))
    draw.text((xx + 1, 1), str(x), fill=(180, 0, 0))
for y in range(box[1], box[3], 14):
    yy = (y - box[1]) * 6
    draw.line((0, yy, pic.size[0], yy), fill=(210, 210, 210))
    draw.text((1, yy + 1), str(y), fill=(0, 0, 160))
pic.save(r"C:\mud\_ankh-sleep4.png")
print("saved")
