from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((680, 0, 840, 100)).resize((640, 400), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 680 <= r["x"] <= 840 and 0 <= r["y"] <= 100:
        x = (r["x"] - 680) * 4
        y = r["y"] * 4
        color = (255, 0, 0) if r["kind"] == "circle" else (0, 90, 220)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=color)
        draw.text((x + 3, min(y + 4, 380)), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-deosil.png")
print("saved")
