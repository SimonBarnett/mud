from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((90, 270, 280, 380)).resize((760, 440), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 90 <= r["x"] <= 280 and 270 <= r["y"] <= 380:
        x = (r["x"] - 90) * 4
        y = (r["y"] - 270) * 4
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 128, 255)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=color)
        draw.text((x + 4, y - 8), f"{r['x']},{r['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_am-dimwell-west.png")

print("rooms 90-280 x 270-380")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 90 <= r["x"] <= 280 and 270 <= r["y"] <= 380:
        print(r["x"], r["y"], r["kind"], r.get("name"))
