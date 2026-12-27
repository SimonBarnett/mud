from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (1020, 180, 1100, 340)
crop = img.crop(box).resize(((box[2] - box[0]) * 6, (box[3] - box[1]) * 6), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        x = (room["x"] - box[0]) * 6
        y = (room["y"] - box[1]) * 6
        color = (255, 0, 0) if room["kind"] == "circle" else (0, 80, 255)
        draw.rectangle((x - 3, y - 3, x + 3, y + 3), outline=color)
# mark expected 14px steps north of 1054,256
for y in range(200, 300, 14):
    x = (1054 - box[0]) * 6
    yy = (y - box[1]) * 6
    draw.line((x - 8, yy, x + 8, yy), fill=(255, 0, 255))
crop.save(r"C:\mud\_ankh-spa2.png")
print("circles x 1035-1075 y 190-340")
for room in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if room["kind"] == "circle" and 1035 <= room["x"] <= 1075 and 190 <= room["y"] <= 340:
        print(room["x"], room["y"])
