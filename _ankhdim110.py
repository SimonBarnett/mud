from PIL import Image

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
# Wider Ankh-side view covering Chrono, Phedre, Maudlin and King's Bridge.
im.crop((480, 560, 820, 860)).resize((680, 600), Image.NEAREST).save(r"C:\mud\_ankh-phedre-wide.png")
print("saved")
