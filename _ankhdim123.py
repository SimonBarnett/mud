from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((560, 700, 980, 820)).resize((1260, 360), Image.NEAREST).save(r"C:\mud\_ankh-shore.png")
print("saved")
