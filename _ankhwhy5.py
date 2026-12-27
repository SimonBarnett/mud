import daftjunk_minimap as m
from PIL import Image

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
print("block", " ".join(m.room_block(text).split())[:300])
fix_x, fix_y = 480, 368
print("ne", m.snap("Ankh-Morpork", fix_x, fix_y, "northeast"))
rooms = m.rooms("Ankh-Morpork")
print("near stamp")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 450 <= r["x"] <= 520 and 330 <= r["y"] <= 400:
        print(r["x"], r["y"], r["kind"], r.get("name"))
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
img.crop((430, 320, 540, 420)).resize((440, 400), Image.NEAREST).save(r"C:\mud\_am-myrtle.png")
