from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()
rooms = m.rooms("Ankh-Morpork")
print("stored")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 230 <= r["x"] <= 340 and 420 <= r["y"] <= 480:
        print(r["x"], r["y"], r["kind"], r.get("name"))

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    return sum(1 for dx, dy in pts if pix[x+dx, y+dy][0] < 60 and pix[x+dx, y+dy][1] < 60 and pix[x+dx, y+dy][2] < 60)

print("rings")
kept = []
for y in range(425, 475):
    for x in range(240, 340):
        if score(x, y) < 6:
            continue
        if any(abs(x-kx)<=4 and abs(y-ky)<=4 for kx, ky, *_ in kept):
            continue
        kept.append((x, y, score(x, y), pix[x, y]))
for item in kept:
    print(item)

crop = img.crop((220, 420, 340, 490)).resize((480, 280), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in rooms:
    if 220 <= r["x"] <= 340 and 420 <= r["y"] <= 490:
        px = (r["x"] - 220) * 4
        py = (r["y"] - 420) * 4
        draw.ellipse((px-4, py-4, px+4, py+4), outline=(255, 0, 0))
crop.save(r"C:\mud\_am-canal-annot.png")
