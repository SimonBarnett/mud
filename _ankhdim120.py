from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((500, 680, 820, 860)).resize((960, 540), Image.NEAREST).save(r"C:\mud\_ankh-cut-ankh.png")
print("saved")
