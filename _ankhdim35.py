from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Look for a circle outline near the Fast Lane / Endless junction.
for y in range(10, 28):
    dark = []
    for x in range(540, 562):
        r, g, b = img.getpixel((x, y))
        if r < 40 and g < 40 and b < 40:
            dark.append(x)
    if dark:
        print(y, dark)
print("pixel 550,18", img.getpixel((550, 18)))
print("pixel 550,32", img.getpixel((550, 32)))
print("pixel 536,18", img.getpixel((536, 18)))
