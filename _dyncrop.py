"""Crop the disc spectator icon bar so the containers button can be clicked."""
from PIL import Image

src = Image.open(r"C:\mud\_disc_frozen.png")
print("SIZE", src.size)
for name, box in (
    ("a", (1050, 20, 1240, 280)),
    ("b", (1120, 20, 1280, 320)),
    ("c", (980, 20, 1160, 280)),
):
    crop = src.crop(box)
    path = rf"C:\mud\_disc-icons-{name}.png"
    crop.save(path)
    print(name, box, path)
