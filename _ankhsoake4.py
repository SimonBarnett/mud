from PIL import Image
import daftjunk_minimap as m

city = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
city.crop((130, 420, 250, 520)).resize((480, 400), Image.NEAREST).save(r"C:\mud\_am-cafe2.png")
rooms = m.rooms("Ankh-Morpork")
print("rooms x>=130 y 420-520")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if r["x"] >= 130 and 420 <= r["y"] <= 520:
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {r.get('name')}")

# snap east from candidate ladder rooms
for start in ((144, 465), (144, 493), (130, 465), (116, 465), (144, 451), (158, 451), (172, 451)):
    x, y = start
    print("START", start)
    ok = True
    for i in range(5):
        nxt = m.snap("Ankh-Morpork", x, y, "east")
        if not nxt:
            print("  FAIL east from", x, y)
            ok = False
            break
        x, y = nxt["x"], nxt["y"]
        print(f"  east {x},{y}")
    if ok:
        print("  END", x, y)
