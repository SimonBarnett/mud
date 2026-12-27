from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((200, 260, 360, 380)).resize((640, 480), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 200 <= r["x"] <= 360 and 260 <= r["y"] <= 380 and r["kind"] == "circle":
        px = (r["x"] - 200) * 4
        py = (r["y"] - 260) * 4
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
crop.save(r"C:\mud\_am-dimwell-annot2.png")
print("wrote")
