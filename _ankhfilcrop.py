from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (600, 770, 780, 860)
crop = im.crop(box).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]:
        px = (r["x"]-box[0])*4
        py = (r["y"]-box[1])*4
        color = (255,0,0) if r["kind"]=="circle" else (0,90,255)
        draw.rectangle((px-4, py-4, px+4, py+4), outline=color)
        draw.text((px+5, py-7), f"{r['x']},{r['y']}", fill=(160,0,0))
crop.save(r"C:\mud\_ankh-filigree-crop.png")
print("saved")
