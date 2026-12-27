from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

def dump(cx, cy, rad=8):
    print(f"--- {cx},{cy} ---")
    for y in range(cy - rad, cy + rad + 1):
        row = []
        for x in range(cx - rad, cx + rad + 1):
            r, g, b = px[x, y]
            if r < 40 and g < 40 and b < 40:
                row.append("#")
            elif g > r + 20 and g > b + 20:
                row.append("g")
            elif r > 240 and g > 240 and b > 240:
                row.append(".")
            else:
                row.append("+")
        print(f"{y:4d} {''.join(row)}")

dump(1054, 256)
dump(1054, 298)
# walk north looking for non-green non-white blobs
print("non-green columns x 1040-1070 y 190-255")
for y in range(190, 256):
    cols = []
    for x in range(1040, 1072):
        r, g, b = px[x, y]
        green = g > r + 15 and g > b + 15
        if not green:
            cols.append(f"{x}:{r},{g},{b}")
    if cols:
        print(y, " ".join(cols[:24]))
