from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (1000, 200, 1140, 360)
crop = img.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for room in m.rooms("Ankh-Morpork"):
    if box[0] <= room["x"] <= box[2] and box[1] <= room["y"] <= box[3] and room["kind"] == "circle":
        x = (room["x"] - box[0]) * 4
        y = (room["y"] - box[1]) * 4
        draw.rectangle((x - 3, y - 3, x + 3, y + 3), outline=(255, 0, 0))
        draw.text((x + 4, y - 6), f"{room['x']},{room['y']}", fill=(180, 0, 0))
crop.save(r"C:\mud\_ankh-spa3.png")

px = img.load()

def is_black(p):
    return p[0] < 40 and p[1] < 40 and p[2] < 40

def is_brown(p):
    return 90 <= p[0] <= 170 and 30 <= p[1] <= 100 and p[2] < 40

# Find 10x10 ring centres whose outline is mostly black or brown.
print("rings")
for y in range(200, 350):
    for x in range(1000, 1140):
        # centre candidate: look at 10x10 box with top-left (x-4, y-4) if centre is x+? 
        # stored centre is top-left + 4
        tlx, tly = x - 4, y - 4
        outline = []
        for dy, row in enumerate((
            "...####...",
            ".########.",
            ".##....##.",
            "##......##",
            "##......##",
            "##......##",
            "##......##",
            ".##....##.",
            ".########.",
            "...####...",
        )):
            for dx, ch in enumerate(row):
                if ch == "#":
                    outline.append(px[tlx + dx, tly + dy])
        black = sum(1 for p in outline if is_black(p))
        brown = sum(1 for p in outline if is_brown(p))
        if black >= 24 or brown >= 24:
            kind = "black" if black >= brown else "brown"
            known = any(abs(r["x"] - x) <= 2 and abs(r["y"] - y) <= 2 and r["kind"] == "circle" for r in m.rooms("Ankh-Morpork"))
            if not known:
                print(kind, x, y, "black", black, "brown", brown)
