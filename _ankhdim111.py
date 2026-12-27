from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((620, 680, 980, 900)).resize((720, 440), Image.NEAREST).save(r"C:\mud\_ankh-cut.png")
print(im.size)
