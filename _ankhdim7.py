from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((140, 190, 280, 320)).resize((700, 650), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 140 <= r["x"] <= 280 and 190 <= r["y"] <= 320:
        x = (r["x"] - 140) * 5
        y = (r["y"] - 190) * 5
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 90, 220)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=color)
        draw.text((x + 4, y - 8), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-dimwell-chain.png")
print("circles")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if r["kind"] == "circle" and 140 <= r["x"] <= 280 and 190 <= r["y"] <= 320:
        print(r["x"], r["y"])
