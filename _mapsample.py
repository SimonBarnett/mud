from PIL import Image
from collections import Counter

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
w, h = im.size
print("size", w, h)

# Sample a known street area: Filigree search hit was (667, 809)
for y in range(800, 830):
    row = []
    for x in range(650, 690):
        row.append(im.getpixel((x, y)))
    # print unique-ish
print("crop around 667,809")
for y in range(800, 825):
    vals = [im.getpixel((x, y)) for x in range(655, 685)]
    print(y, vals)

# Most common non-white colors
c = Counter()
for y in range(0, h, 2):
    for x in range(0, w, 2):
        p = im.getpixel((x, y))
        if p != (255, 255, 255):
            c[p] += 1
print("top colors")
for p, n in c.most_common(25):
    print(n, p)
