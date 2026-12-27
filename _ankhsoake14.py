from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    return sum(1 for dx, dy in pts if pix[x+dx, y+dy][0] < 50 and pix[x+dx, y+dy][1] < 50 and pix[x+dx, y+dy][2] < 50)

kept = []
for y in range(440, 485):
    for x in range(190, 250):
        s = score(x, y)
        if s >= 6:
            if any(abs(x-kx)<=4 and abs(y-ky)<=4 for _, kx, ky in kept):
                continue
            kept.append((s, x, y))
for item in sorted(kept, key=lambda t: (t[2], t[1])):
    print(item)
