from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((360, 680, 760, 980)).resize((800, 600), Image.NEAREST).save(r"C:\mud\_ankh-cut-west.png")
im.resize((677, 628), Image.NEAREST).save(r"C:\mud\_ankh-full-half.png")
print("saved")
