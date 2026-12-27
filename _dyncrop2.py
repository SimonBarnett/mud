"""Crop the closed-panel disc icon bar."""
from PIL import Image

src = Image.open(r"C:\mud\_disc-pack.png")
src.crop((1100, 0, 1230, 260)).save(r"C:\mud\_disc-icons-now.png")
print(src.size)
