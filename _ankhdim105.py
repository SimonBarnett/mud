from PIL import Image, ImageDraw
import disc_db
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (470, 640, 700, 820)
crop = im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3] and room["kind"] == "circle":
        px = (room["x"] - box[0]) * 3
        py = (room["y"] - box[1]) * 3
        draw.ellipse((px - 4, py - 4, px + 4, py + 4), outline=(255, 0, 0))
crop.save(r"C:\mud\_ankh-butts-west.png")
print("circles")
for room in m.rooms("Ankh-Morpork"):
    if 500 <= room["x"] <= 680 and 650 <= room["y"] <= 800 and room["kind"] == "circle":
        print(room["x"], room["y"])
print("west from 634,676", m.snap("Ankh-Morpork", 634, 676, "west", "circle"))
steps = disc_db.load_route("Ankh")
for i in range(553, 575):
    print(i + 1, steps[i][0], " ".join(steps[i][1].split())[:110])
