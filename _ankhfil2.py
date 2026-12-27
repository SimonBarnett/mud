from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (680, 790, 770, 840)
crop = im.crop(box).resize(((box[2]-box[0])*6, (box[3]-box[1])*6), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]:
        px = (r["x"]-box[0])*6
        py = (r["y"]-box[1])*6
        draw.rectangle((px-5, py-5, px+5, py+5), outline=(255,0,0))
        draw.text((px+6, py-8), f"{r['x']},{r['y']} {r['kind'][0]}", fill=(180,0,0))
crop.save(r"C:\mud\_ankh-filigree-tight.png")
print("saved", crop.size)
