from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Spa Lane runs northwest from the Hopesprings junction toward The Tump.
box = (980, 160, 1160, 360)
crop = img.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        x = (room["x"] - box[0]) * 3
        y = (room["y"] - box[1]) * 3
        color = (255, 0, 0) if room["kind"] == "circle" else (0, 0, 255)
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), outline=color)
crop.save(r"C:\mud\_ankh-spa.png")
print("saved", crop.size)
print("near 1054,256")
for room in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    dx = room["x"] - 1054
    dy = room["y"] - 256
    if dx * dx + dy * dy <= 90 * 90:
        print(room["x"], room["y"], room["kind"], room.get("name"), "d", round((dx * dx + dy * dy) ** 0.5, 1))
print("north candidates")
for room in m.rooms("Ankh-Morpork"):
    if room["y"] < 256 and abs(room["x"] - 1054) <= 40 and room["y"] >= 160:
        print(room["x"], room["y"], room["kind"], room.get("name"))
