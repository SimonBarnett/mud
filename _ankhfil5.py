from PIL import Image
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = im.load()
# print a small window north of 760,802 and around 746-774, 785-820
for y in range(784, 822):
    row = []
    for x in range(740, 790):
        r,g,b = px[x,y]
        if r>240 and g>240 and b>240:
            row.append(".")
        elif r<40 and g<40 and b<40:
            row.append("#")
        elif b>r+30 and b>g:
            row.append("b")
        elif r>180 and g<80 and b>180:
            row.append("P")
        elif g>r+20 and g>b:
            row.append("g")
        else:
            row.append("+")
    print(f"{y:4} {''.join(row)}")
