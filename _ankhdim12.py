from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((300, 180, 480, 320)).resize((720, 560), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 300 <= r["x"] <= 480 and 180 <= r["y"] <= 320:
        x = (r["x"] - 300) * 4
        y = (r["y"] - 180) * 4
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 90, 220)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=color)
        draw.text((x + 3, y - 8), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-grunefair-east.png")
print("snap from 354,242")
for direction in ("northeast", "east", "south", "west"):
    hit = m.snap("Ankh-Morpork", 354, 242, direction, "circle")
    print(direction, None if not hit else (hit["x"], hit["y"], hit["kind"], hit.get("name")))
