from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
known = {(r["x"], r["y"]) for r in m.rooms("Ankh-Morpork") if r["kind"] == "circle"}
# reuse scanner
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

crop = img.crop((940, 430, 1040, 540)).resize((500, 550), Image.NEAREST)
draw = ImageDraw.Draw(crop)
print("missing")
for x, y, n in sorted(clusters, key=lambda c: (c[1], c[0])):
    if n < 3:
        continue
    near = any(abs(x - kx) <= 4 and abs(y - ky) <= 4 for kx, ky in known)
    if near:
        continue
    print(x, y, n)
    px = (x - 940) * 5
    py = (y - 430) * 5
    draw.ellipse((px - 4, py - 4, px + 4, py + 4), outline=(255, 0, 0))
    draw.text((px + 5, py - 6), f"{x},{y}", fill=(180, 0, 0))
crop.save(r"C:\mud\_am-mortlake-miss.png")
