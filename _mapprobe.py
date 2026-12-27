from PIL import Image

def dump(path, x0, y0, x1, y1):
    im = Image.open(path).convert("RGB")
    print("===", path, im.size)
    for y in range(y0, y1):
        row = []
        for x in range(x0, x1):
            p = im.getpixel((x, y))
            if p == (255, 255, 255):
                row.append(".")
            elif p == (0, 0, 0):
                row.append("#")
            elif p == (132, 132, 132):
                row.append("g")
            else:
                row.append("C")
        print(f"{y:4d} {''.join(row)}")

# Find a circle: scan Ankh for a white pixel surrounded... just dump a known area
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# locate first black ring by scanning
found = None
for y in range(700, 900):
    for x in range(600, 800):
        if im.getpixel((x, y)) == (0, 0, 0) and im.getpixel((x + 3, y + 3)) == (255, 255, 255):
            # possible
            found = (x, y)
            break
    if found:
        break
print("seed", found)
if found:
    x, y = found
    dump(r"C:\mud\daftjunk\Ankh-Morpork.png", x - 2, y - 2, x + 16, y + 14)

for name in ["Bes_Pelargic", "Djelibeybi", "Ramtops", "Genua", "Sto_Lat"]:
    im = Image.open(rf"C:\mud\daftjunk\{name}.png").convert("RGB")
    w, h = im.size
    # find a nonwhite nonblack pixel cluster near center-ish
    print("\nMAP", name, w, h)
    # sample unique colors count
    colors = set()
    for y in range(0, h, 3):
        for x in range(0, w, 3):
            colors.add(im.getpixel((x, y)))
    print("sampled colors", len(colors))
