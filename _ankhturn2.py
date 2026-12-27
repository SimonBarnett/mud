from PIL import Image, ImageDraw
import daftjunk_minimap as m
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (920, 780, 1000, 850)
crop = im.crop(box).resize(((box[2]-box[0])*5, (box[3]-box[1])*5), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]:
        px=(r["x"]-box[0])*5; py=(r["y"]-box[1])*5
        draw.rectangle((px-4,py-4,px+4,py+4), outline=(255,0,0))
        draw.text((px+5, py-8), f"{r['x']},{r['y']}", fill=(180,0,0))
crop.save(r"C:\mud\_ankh-maul-junc.png")
print("saved")
