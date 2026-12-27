from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (740, 770, 860, 860)
crop = im.crop(box).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3] and r["kind"]=="circle":
        px = (r["x"]-box[0])*4
        py = (r["y"]-box[1])*4
        draw.ellipse((px-5, py-5, px+5, py+5), outline=(255,0,0), width=2)
        draw.text((px+6, py-8), f"{r['x']},{r['y']}", fill=(160,0,0))
crop.save(r"C:\mud\_ankh-filigree-east.png")
print("circles east of 740 y 770-860:")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if r["kind"]=="circle" and 740 <= r["x"] <= 900 and 770 <= r["y"] <= 900:
        print(r["x"], r["y"])
