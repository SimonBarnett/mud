from PIL import Image, ImageDraw
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (470, 730, 760, 820)
crop = im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3] and room["kind"] == "circle":
        px = (room["x"] - box[0]) * 3
        py = (room["y"] - box[1]) * 3
        draw.ellipse((px - 4, py - 4, px + 4, py + 4), outline=(255, 0, 0))
        draw.text((px + 5, py - 8), f"{room['x']},{room['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_ankh-westend.png")
print("saved")
