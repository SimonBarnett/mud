from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()
rooms = m.rooms("Ankh-Morpork")
have = {(r["x"], r["y"]) for r in rooms}

def dark_ring(x, y):
    pts = [(x, y-4), (x, y+4), (x-4, y), (x+4, y), (x-3, y-3), (x+3, y-3), (x-3, y+3), (x+3, y+3)]
    dark = 0
    for px, py in pts:
        p = pix[px, py]
        if p[0] < 40 and p[1] < 40 and p[2] < 40:
            dark += 1
    return dark

print("rings near soake south")
for y in range(470, 530):
    for x in range(180, 250):
        if dark_ring(x, y) >= 6:
            near = any(abs(x-hx) <= 3 and abs(y-hy) <= 3 for hx, hy in have)
            if not near:
                print("miss", x, y, pix[x, y], dark_ring(x, y))

print("detected")
for r in rooms:
    if 180 <= r["x"] <= 250 and 470 <= r["y"] <= 530:
        print(r["x"], r["y"], r["kind"], r.get("name"))

# pixel sketch
print("sketch")
for y in range(468, 530, 2):
    row = []
    for x in range(180, 250, 2):
        p = pix[x, y]
        if p[0] < 40 and p[1] < 40 and p[2] < 40:
            row.append("#")
        elif p[2] > 180 and p[0] < 180:
            row.append("~")
        elif min(p) > 240:
            row.append(".")
        else:
            row.append("+")
    print(f"{y:3} {''.join(row)}")
