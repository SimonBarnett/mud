from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
# West end of the Cut and the Ankh bank west of Chrono.
im.crop((700, 700, 1100, 980)).resize((800, 560), Image.NEAREST).save(r"C:\mud\_ankh-kings.png")
print("saved")
