from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# diagonal toward rimwards from the room list
crop = img.crop((100, 40, 340, 230)).resize((480, 380), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 100 <= r["x"] <= 340 and 40 <= r["y"] <= 230 and r["kind"] == "circle":
        px = (r["x"] - 100) * 2
        py = (r["y"] - 40) * 2
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
crop.save(r"C:\mud\_am-edgeway2.png")
print("wrote")
