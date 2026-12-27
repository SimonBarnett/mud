from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (660, 440, 820, 560)
crop = im.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        px = (room["x"] - box[0]) * 4
        py = (room["y"] - box[1]) * 4
        draw.rectangle((px - 5, py - 5, px + 5, py + 5), outline=(255, 0, 0))
        draw.text((px + 6, py - 8), f"{room['x']},{room['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-phedre-junc.png")
print("circles")
for room in m.rooms("Ankh-Morpork"):
    if 660 <= room["x"] <= 820 and 440 <= room["y"] <= 560:
        print(room["x"], room["y"], room["kind"], room.get("name"))
