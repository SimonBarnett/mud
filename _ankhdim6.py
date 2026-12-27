from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((80, 140, 380, 340)).resize((900, 600), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 80 <= r["x"] <= 380 and 140 <= r["y"] <= 340:
        x = (r["x"] - 80) * 3
        y = (r["y"] - 140) * 3
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 90, 220)
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), outline=color)
        draw.text((x + 2, y - 8), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-endless-dimwell.png")
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 80 <= r["x"] <= 380 and 140 <= r["y"] <= 340:
        print(r["x"], r["y"], r["kind"], r.get("name"))
