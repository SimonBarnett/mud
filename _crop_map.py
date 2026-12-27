"""Crop the current minimap."""
from PIL import Image
image = Image.open(r"C:\mud\_stepcancel.png")
crop = image.crop((960, 40, 1180, 220))
crop = crop.resize((crop.width * 2, crop.height * 2))
crop.save(r"C:\mud\_map-crop.png")
print("ok")
