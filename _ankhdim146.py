from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (680, 400, 900, 620)
crop = im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3] and room["kind"] == "circle":
        px = (room["x"] - box[0]) * 3
        py = (room["y"] - box[1]) * 3
        draw.rectangle((px - 4, py - 4, px + 4, py + 4), outline=(255, 0, 0))
        draw.text((px + 5, py - 7), f"{room['x']},{room['y']}", fill=(180, 0, 0))
# mark the Maudlin label
px = (776 - box[0]) * 3
py = (490 - box[1]) * 3
draw.ellipse((px - 8, py - 8, px + 8, py + 8), outline=(0, 0, 255))
crop.save(r"C:\mud\_ankh-maudlin-label.png")
print("saved")
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and 700 <= room["x"] <= 860 and 420 <= room["y"] <= 560:
        print(room["x"], room["y"])
