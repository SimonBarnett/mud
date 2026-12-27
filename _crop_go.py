"""Crop the full-map Go button."""
from PIL import Image
image = Image.open(r"C:\mud\_stepcancel.png")
crop = image.crop((0, 980, 500, 1070))
crop = crop.resize((crop.width * 2, crop.height * 2))
crop.save(r"C:\mud\_go-crop.png")
print(crop.size)
