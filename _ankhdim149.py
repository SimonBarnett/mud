from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (720, 460, 840, 540)
crop = im.crop(box).resize(((box[2] - box[0]) * 5, (box[3] - box[1]) * 5), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        print(room["x"], room["y"], room["kind"], room.get("name"))
        px = (room["x"] - box[0]) * 5
        py = (room["y"] - box[1]) * 5
        draw.rectangle((px - 6, py - 6, px + 6, py + 6), outline=(255, 0, 0))
        draw.text((px + 7, py - 8), f"{room['x']},{room['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-maudlin-junc.png")
print("saved")
