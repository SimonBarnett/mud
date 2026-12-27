from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (620, 540, 740, 700)
pic = img.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(pic)
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        x = (room["x"] - box[0]) * 3
        y = (room["y"] - box[1]) * 3
        draw.rectangle((x - 3, y - 3, x + 3, y + 3), outline=(255, 0, 0))
        draw.text((x + 3, y - 8), f"{room['x']},{room['y']}", fill=(160, 0, 0))
pic.save(r"C:\mud\_ankh-chrono2.png")
print("circles south of 676,634")
for room in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if room["kind"] == "circle" and 640 <= room["x"] <= 720 and 620 <= room["y"] <= 700:
        print(room["x"], room["y"])
print("snap south", m.snap("Ankh-Morpork", 676, 634, "south", "circle"))
print("snap southwest", m.snap("Ankh-Morpork", 676, 634, "southwest", "circle"))
