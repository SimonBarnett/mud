from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((940, 430, 1040, 540)).resize((500, 550), Image.NEAREST)
crop.save(r"C:\mud\_am-mortlake-tight.png")

# Grey or black ring centres: left and right outline pixels about 4 away.
def outline(p):
    return p[0] < 160 and p[1] < 160 and p[2] < 160 and abs(p[0] - p[1]) < 20

hits = []
for y in range(440, 535):
    for x in range(940, 1035):
        if outline(img.getpixel((x - 4, y))) and outline(img.getpixel((x + 4, y))) and outline(img.getpixel((x, y - 4))) and outline(img.getpixel((x, y + 4))):
            hits.append((x, y))
clusters = []
for x, y in hits:
    for c in clusters:
        if abs(c[0] - x) <= 3 and abs(c[1] - y) <= 3:
            c[2] += 1
            break
    else:
        clusters.append([x, y, 1])
print("clusters", len(clusters))
for x, y, n in sorted(clusters, key=lambda c: (c[1], c[0])):
    print(x, y, n)
