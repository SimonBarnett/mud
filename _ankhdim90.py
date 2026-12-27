from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = img.load()
for y in range(420, 480):
    xs = [x for x in range(600, 730) if px[x, y] != (255, 255, 255)]
    if xs:
        # compress runs
        runs = []
        start = prev = xs[0]
        for x in xs[1:]:
            if x == prev + 1:
                prev = x
            else:
                runs.append(f"{start}-{prev}" if start != prev else str(start))
                start = prev = x
        runs.append(f"{start}-{prev}" if start != prev else str(start))
        print(y, " ".join(runs))
