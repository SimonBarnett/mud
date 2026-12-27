from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()
rooms = m.rooms("Ankh-Morpork")

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    return sum(1 for dx, dy in pts if pix[x+dx, y+dy][0] < 50 and pix[x+dx, y+dy][1] < 50 and pix[x+dx, y+dy][2] < 50)

print("stored")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 100 <= r["x"] <= 260 and 290 <= r["y"] <= 400:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("missing")
kept = []
for y in range(290, 400):
    for x in range(100, 260):
        if score(x, y) < 7:
            continue
        if any(abs(x-r["x"]) <= 4 and abs(y-r["y"]) <= 4 for r in rooms):
            continue
        if any(abs(x-kx) <= 4 and abs(y-ky) <= 4 for kx, ky in kept):
            continue
        kept.append((x, y))
print(kept)
img.crop((90, 270, 280, 420)).resize((570, 450), Image.NEAREST).save(r"C:\mud\_am-dimwell3.png")
