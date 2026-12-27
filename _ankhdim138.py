from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((560, 620, 720, 760)).resize((640, 560), Image.NEAREST).save(r"C:\mud\_ankh-634.png")
print("saved")
