from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (600, 680, 860, 820)
crop = im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3] and room["kind"] == "circle":
        px = (room["x"] - box[0]) * 3
        py = (room["y"] - box[1]) * 3
        draw.rectangle((px - 4, py - 4, px + 4, py + 4), outline=(255, 0, 0))
        draw.text((px + 5, py - 7), f"{room['x']},{room['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_ankh-shore2.png")
print("saved")
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and 600 <= room["x"] <= 860 and 680 <= room["y"] <= 820:
        print(room["x"], room["y"])
