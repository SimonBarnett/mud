from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
# South Ankh shore west of Chrono, where Phedre meets the river.
im.crop((480, 640, 700, 800)).resize((880, 640), Image.NEAREST).save(r"C:\mud\_ankh-phedre-west.png")
print("saved")
