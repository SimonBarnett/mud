from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = img.load()

def score(x, y):
    pts = [(0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]
    return sum(1 for dx, dy in pts if pix[x+dx, y+dy][0] < 50 and pix[x+dx, y+dy][1] < 50 and pix[x+dx, y+dy][2] < 50)

print("best near line 480,368 -> 522,326")
for t in range(0, 11):
    x = 480 + int(42 * t / 10)
    y = 368 - int(42 * t / 10)
    best = (0, x, y)
    for yy in range(y-6, y+7):
        for xx in range(x-6, x+7):
            s = score(xx, yy)
            if s > best[0]:
                best = (s, xx, yy)
    print(t, "expect", x, y, "best", best)
