"""Save AM_Docks crops and list indoor room counts."""
from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
print("SIZE", img.size)
img.crop((0, 0, 500, 378)).save(r"C:\mud\_am-docks-left.png")
img.crop((450, 0, 950, 378)).save(r"C:\mud\_am-docks-mid.png")
img.crop((900, 0, 1387, 378)).save(r"C:\mud\_am-docks-right.png")
print("loaded", len(m.rooms("AM_Docks")))
print("WROTE")
