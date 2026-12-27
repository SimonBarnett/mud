from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((600, 640, 860, 800)).resize((1040, 640), Image.NEAREST).save(r"C:\mud\_ankh-phedre-east.png")
print("saved")
