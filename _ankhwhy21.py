import daftjunk_minimap as m
from PIL import Image, ImageDraw

rooms = m.rooms("Ankh-Morpork")
print("near 718,312")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 680 <= r["x"] <= 760 and 270 <= r["y"] <= 350:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("candidates nw")
scored = []
for r in rooms:
    dx = r["x"] - 718
    dy = r["y"] - 312
    if dx >= 0 or dy >= 0:
        continue
    dist = (dx*dx+dy*dy)**0.5
    if dist <= 90:
        align = (-dx - dy) / (2**0.5) / dist
        scored.append((round(dist,1), round(align,2), r["x"], r["y"], r["kind"]))
for item in sorted(scored)[:10]:
    print(item)
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((660, 250, 760, 360)).resize((400, 440), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in rooms:
    if 660 <= r["x"] <= 760 and 250 <= r["y"] <= 360:
        px = (r["x"]-660)*4
        py = (r["y"]-250)*4
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255,0,0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140,0,0))
crop.save(r"C:\mud\_am-park.png")
