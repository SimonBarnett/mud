from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Blue bridge glyphs near Maudlin.
hits = []
for y in range(470, 530):
    for x in range(740, 840):
        r, g, b = im.getpixel((x, y))
        if b > 140 and r < 80 and g < 80:
            hits.append((x, y))
if not hits:
    print("no blue")
else:
    xs = [p[0] for p in hits]
    ys = [p[1] for p in hits]
    print("blue", min(xs), min(ys), max(xs), max(ys), "n", len(hits))
    print("center", (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2)
# Also print nearby circles
import daftjunk_minimap as m
for room in m.rooms("Ankh-Morpork"):
    if 740 <= room["x"] <= 840 and 470 <= room["y"] <= 540:
        print(room["x"], room["y"], room["kind"], room.get("name"))
