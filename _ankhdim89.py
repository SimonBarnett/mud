from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()
print("nonwhite y=448..456 x=612..716")
for y in range(448, 457):
    cols = []
    for x in range(612, 717):
        p = px[x, y]
        if p != (255, 255, 255):
            cols.append(f"{x}:{p[0]},{p[1]},{p[2]}")
    print(y, " ".join(cols[:40]), "count", len(cols))
