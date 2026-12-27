import daftjunk_minimap as m
from PIL import Image

rooms = m.rooms("Ankh-Morpork")
print("near 214,480")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 160 <= r["x"] <= 280 and 450 <= r["y"] <= 520:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name')}")
print("snap south", m.snap("Ankh-Morpork", 214, 480, "south"))
print("snap east", m.snap("Ankh-Morpork", 214, 480, "east"))
city = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
city.crop((170, 450, 280, 530)).resize((440, 320), Image.NEAREST).save(r"C:\mud\_am-soake-south2.png")
