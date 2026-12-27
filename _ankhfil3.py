from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (690, 775, 770, 830)
crop = im.crop(box).resize(((box[2]-box[0])*5, (box[3]-box[1])*5), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]:
        px = (r["x"]-box[0])*5
        py = (r["y"]-box[1])*5
        draw.rectangle((px-4, py-4, px+4, py+4), outline=(255,0,0))
        draw.text((px+5, py+5), f"{r['x']},{r['y']}", fill=(160,0,0))
crop.save(r"C:\mud\_ankh-filigree-ns.png")
print("ok")
# squares immediately north or south of Filigree circles y=802
rooms = m.rooms("Ankh-Morpork")
for c in rooms:
    if c["kind"]=="circle" and c["y"]==802 and 620 <= c["x"] <= 790:
        north = [r for r in rooms if abs(r["x"]-c["x"])<=8 and 780 <= r["y"] <= 796]
        south = [r for r in rooms if abs(r["x"]-c["x"])<=8 and 808 <= r["y"] <= 824]
        print(c["x"], "N", [(r["x"], r["y"], r["kind"], r.get("name")) for r in north], "S", [(r["x"], r["y"], r["kind"], r.get("name")) for r in south])
