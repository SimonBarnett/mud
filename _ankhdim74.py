from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (1010, 155, 1110, 230)
crop = img.crop(box).resize(((box[2] - box[0]) * 5, (box[3] - box[1]) * 5), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        x = (room["x"] - box[0]) * 5
        y = (room["y"] - box[1]) * 5
        color = (255, 0, 0) if room["kind"] == "circle" else (0, 0, 255)
        draw.rectangle((x - 3, y - 3, x + 3, y + 3), outline=color)
        if room["kind"] == "circle":
            draw.text((x + 4, y - 8), f"{room['x']},{room['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-tump3.png")
print("ok")
