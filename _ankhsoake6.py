import daftjunk_minimap as m
from PIL import Image

rooms = m.rooms("Ankh-Morpork")
print("near cafe/soake")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 170 <= r["x"] <= 250 and 400 <= r["y"] <= 500:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name')}")

city = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
city.crop((160, 400, 250, 500)).resize((360, 400), Image.NEAREST).save(r"C:\mud\_am-soake-cafe.png")
