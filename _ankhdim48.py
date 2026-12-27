from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
for y in range(444, 462):
    dark = [x for x in range(1088, 1106) if max(img.getpixel((x, y))) < 80]
    if dark:
        print(y, dark[:12], "...", dark[-3:])
