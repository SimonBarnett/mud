from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
print("row 452")
for x in range(960, 1030):
    print(x, img.getpixel((x, 452)), end="  ")
    if x % 8 == 7:
        print()
print()
print("--- columns around likely centres ---")
for x in range(968, 1026, 2):
    col = [img.getpixel((x, y)) for y in range(446, 460)]
    darks = sum(1 for p in col if p[0] < 80 and p[1] < 80 and p[2] < 80)
    print(x, "darks", darks, "mid", img.getpixel((x, 452)))
