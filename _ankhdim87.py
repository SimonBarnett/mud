from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()
print("black or dark on y 446-458")
for y in range(444, 460):
    xs = [x for x in range(610, 720) if px[x, y][0] < 80 and px[x, y][1] < 80 and px[x, y][2] < 80]
    if xs:
        print(y, xs)
