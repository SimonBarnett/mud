from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
hits = []
for y in range(455, 490):
    for x in range(790, 840):
        if im.getpixel((x, y)) == (0, 0, 255):
            hits.append((x, y))
print("n", len(hits))
if hits:
    xs = [p[0] for p in hits]
    ys = [p[1] for p in hits]
    print(min(xs), min(ys), max(xs), max(ys))
    print("center", round(sum(xs) / len(xs)), round(sum(ys) / len(ys)))
# bridge circles south of the blue glyph: black outlines
print("black rings")
for y in range(470, 530):
    blacks = [x for x in range(800, 835) if im.getpixel((x, y)) == (0, 0, 0)]
    if len(blacks) >= 4:
        print(y, blacks[:12], "...", len(blacks))
