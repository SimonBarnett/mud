from PIL import Image, ImageDraw

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (620, 590, 730, 730)
crop = im.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, label in (
    (676, 606, "606"),
    (676, 634, "634"),
    (662, 648, "648w"),
    (690, 648, "648e"),
    (648, 662, "662w"),
    (690, 662, "662e"),
    (634, 676, "676w"),
    (690, 676, "676e"),
    (676, 690, "690"),
):
    px = (x - box[0]) * 4
    py = (y - box[1]) * 4
    draw.rectangle((px - 6, py - 6, px + 6, py + 6), outline=(255, 0, 0))
    draw.text((px + 8, py - 8), label, fill=(255, 0, 0))
crop.save(r"C:\mud\_ankh-chrono-zoom.png")
print("saved")
