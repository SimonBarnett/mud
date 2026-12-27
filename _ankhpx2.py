from PIL import Image
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = im.load()
# window southeast of 942,802
for y in range(800, 850):
    row=[]
    for x in range(930, 990):
        r,g,b = px[x,y]
        if r>240 and g>240 and b>240: row.append(".")
        elif r<50 and g<50 and b<50: row.append("#")
        else: row.append("+")
    print(f"{y:4} {''.join(row)}")
