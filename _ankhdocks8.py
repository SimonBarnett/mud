"""Find The Soake river end and the underdock ladder exit on the city map."""
from PIL import Image
import daftjunk_minimap as m

# AM_Docks around the ladder
img = Image.open(r"C:\mud\daftjunk\AM_Docks.png").convert("RGB")
img.crop((90, 70, 220, 160)).resize((390, 270), Image.NEAREST).save(r"C:\mud\_am-docks-ladder.png")

city = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# Soake runs down the west side toward the docks
city.crop((0, 300, 220, 520)).resize((440, 440), Image.NEAREST).save(r"C:\mud\_am-soake-south.png")

rooms = m.rooms("Ankh-Morpork")
print("city rooms x<80 y 300-520")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if r["x"] < 90 and 300 <= r["y"] <= 520:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name')}")
