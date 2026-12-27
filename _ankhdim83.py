from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (520, 400, 680, 500)
pic = img.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(pic)
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3]:
        x = (room["x"] - box[0]) * 4
        y = (room["y"] - box[1]) * 4
        draw.rectangle((x - 3, y - 3, x + 3, y + 3), outline=(255, 0, 0))
        draw.text((x + 4, y - 8), f"{room['x']},{room['y']}", fill=(160, 0, 0))
pic.save(r"C:\mud\_ankh-sleep2.png")
print("saved")
