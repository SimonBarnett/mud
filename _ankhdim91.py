from PIL import Image

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (540, 390, 760, 500)
pic = img.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
pic.save(r"C:\mud\_ankh-sleep5.png")
print(pic.size)
