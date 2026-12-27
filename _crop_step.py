"""Crop the step counter row from the disc screenshot."""
from PIL import Image

image = Image.open(r"C:\mud\_stepcancel.png")
crop = image.crop((900, 250, 1260, 460))
crop = crop.resize((crop.width * 3, crop.height * 3))
crop.save(r"C:\mud\_stepcancel-crop.png")
print(image.size, crop.size)
