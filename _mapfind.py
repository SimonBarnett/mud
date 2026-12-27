from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
pix = im.load()

def ch(p):
    if p[0] > 250 and p[1] > 250 and p[2] > 250:
        return "."
    if p[0] < 20 and p[1] < 20 and p[2] < 20:
        return "#"
    if p == (132, 132, 132):
        return "g"
    return "C"

# Print a band through Filigree where circles should be
for y in range(770, 850):
    row = "".join(ch(pix[x, y]) for x in range(620, 760))
    if "#" in row or "C" in row:
        print(f"{y:4d} {row}")
