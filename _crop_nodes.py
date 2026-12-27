"""Crop New Bridge on the currently open full map."""
from PIL import Image
image = Image.open(r"C:\mud\_stepcancel.png")
crop = image.crop((280, 430, 620, 680))
crop.save(r"C:\mud\_nodes.png")
print(crop.size)
