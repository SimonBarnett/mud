from PIL import Image
import daftjunk_minimap as m

city = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
city.crop((80, 400, 260, 530)).resize((540, 390), Image.NEAREST).save(r"C:\mud\_am-cafe.png")
rooms = m.rooms("Ankh-Morpork")
print("rooms")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 80 <= r["x"] <= 260 and 400 <= r["y"] <= 530:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name')}")
