from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
im.crop((620, 620, 860, 860)).resize((720, 720), Image.NEAREST).save(r"C:\mud\_ankh-maudlin.png")
print("saved")
