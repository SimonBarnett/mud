from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((430, 60, 580, 220)).resize((600, 640), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 430 <= r["x"] <= 580 and 60 <= r["y"] <= 220:
        x = (r["x"] - 430) * 4
        y = (r["y"] - 60) * 4
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 90, 220)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=color)
        draw.text((x + 3, y - 8), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-fastlane.png")
print("saved")
