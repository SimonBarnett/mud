import daftjunk_minimap as m
from PIL import Image, ImageDraw

print("from 130,312 se", m.snap("Ankh-Morpork", 130, 312, "southeast"))
print("from 130,312 se circle", m.snap("Ankh-Morpork", 130, 312, "southeast", "circle"))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 100 <= r["x"] <= 200 and 280 <= r["y"] <= 380:
        print(r["x"], r["y"], r["kind"], r.get("name"))
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((90, 270, 210, 390)).resize((480, 480), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 90 <= r["x"] <= 210 and 270 <= r["y"] <= 390:
        px = (r["x"] - 90) * 4
        py = (r["y"] - 270) * 4
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
crop.save(r"C:\mud\_am-dimwell.png")
