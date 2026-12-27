from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (560, 620, 720, 760)
crop = im.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        px = (room["x"] - box[0]) * 4
        py = (room["y"] - box[1]) * 4
        color = (255, 0, 0) if room["kind"] == "circle" else (0, 0, 255)
        draw.rectangle((px - 5, py - 5, px + 5, py + 5), outline=color)
        if room["kind"] == "circle":
            draw.text((px + 6, py - 6), f"{room['x']},{room['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-phedre.png")
print("saved")
for room in m.rooms("Ankh-Morpork"):
    if 600 <= room["x"] <= 720 and 640 <= room["y"] <= 740:
        print(room["x"], room["y"], room["kind"], room.get("name"))
