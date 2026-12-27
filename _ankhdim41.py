from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
for y in range(26, 40):
    dark = [x for x in range(738, 756) if img.getpixel((x, y))[0] < 40 and img.getpixel((x, y))[1] < 40]
    if dark:
        print(y, dark)
print("746,32", img.getpixel((746, 32)))
print("732,32", img.getpixel((732, 32)))
print("760,32", img.getpixel((760, 32)))
