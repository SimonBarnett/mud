from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((800, 620, 1120, 920)).resize((640, 600), Image.NEAREST).save(r"C:\mud\_ankh-eastbank.png")
print("saved")
