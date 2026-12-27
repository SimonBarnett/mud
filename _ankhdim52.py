from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")

def dark(x, y):
    if x < 0 or y < 0 or x >= img.size[0] or y >= img.size[1]:
        return False
    r, g, b = img.getpixel((x, y))
    return r < 50 and g < 50 and b < 50

found = []
for y in range(440, 545):
    for x in range(900, 1035):
        # circle outline: dark pixels left and right about 4-5 away, center not required
        if dark(x - 4, y) and dark(x + 4, y) and dark(x, y - 4) and dark(x, y + 4):
            if not dark(x, y) or True:
                found.append((x, y))

# cluster nearby hits
clusters = []
for x, y in found:
    placed = False
    for c in clusters:
        if abs(c[0] - x) <= 3 and abs(c[1] - y) <= 3:
            c[0] = (c[0] + x) // 2
            c[1] = (c[1] + y) // 2
            c[2] += 1
            placed = True
            break
    if not placed:
        clusters.append([x, y, 1])
for x, y, n in sorted(clusters, key=lambda c: (c[1], c[0])):
    if n >= 1:
        print(x, y, n)
