"""Crop the open disc containers bar."""
from PIL import Image

src = Image.open(r"C:\mud\_disc-pack.png")
src.crop((0, 40, 900, 120)).save(r"C:\mud\_disc-packbar.png")
print("WROTE")
