from PIL import Image
from collections import Counter

# circle outline colors: pixels that form rings. Sample nonwhite colors near detected? 
# Just list colors that appear as the majority of a 10x10 border-like pattern later.
# For now print distinct nonwhite colors per map.
for name in ["Ankh-Morpork", "Bes_Pelargic", "Djelibeybi", "Ramtops", "Genua", "Sto_Lat"]:
    im = Image.open(rf"C:\mud\daftjunk\{name}.png").convert("RGB")
    c = Counter()
    w, h = im.size
    pix = im.load()
    for y in range(h):
        for x in range(w):
            p = pix[x, y]
            if p != (255, 255, 255):
                c[p] += 1
    print("\n", name)
    for p, n in c.most_common(20):
        print(n, p)
