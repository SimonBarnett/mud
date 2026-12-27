from PIL import Image, ImageDraw
import daftjunk_minimap as m
import hunt_loop as h

print("LOCATE", {k: m.locate(h.console()).get(k) for k in ("map","x","y")})
block = m.room_block(h.console())
print("LAND", m.landmark(block))
print("BLOCK", " ".join(block.split())[:350])

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (880, 740, 1020, 880)
crop = im.crop(box).resize(((box[2]-box[0])*3, (box[3]-box[1])*3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3] and r["kind"]=="circle":
        px=(r["x"]-box[0])*3; py=(r["y"]-box[1])*3
        draw.ellipse((px-4,py-4,px+4,py+4), outline=(255,0,0), width=2)
        draw.text((px+5, py-7), f"{r['x']},{r['y']}", fill=(160,0,0))
crop.save(r"C:\mud\_ankh-turnwise.png")
print("circles:")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if r["kind"]=="circle" and 880 <= r["x"] <= 1020 and 740 <= r["y"] <= 900:
        print(r["x"], r["y"])
