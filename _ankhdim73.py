from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()

def brown(p):
    return 80 <= p[0] <= 180 and 20 <= p[1] <= 110 and p[2] < 50

print("scores")
for y in range(170, 210):
    for x in range(1020, 1090):
        b = 0
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                if abs(dx) >= 4 or abs(dy) >= 4:
                    if brown(px[x + dx, y + dy]):
                        b += 1
        if b >= 30:
            print(x, y, b)
