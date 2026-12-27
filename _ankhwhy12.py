from PIL import Image
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
rooms = m.rooms("Ankh-Morpork")
print("east of 564")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 560 <= r["x"] <= 680 and 340 <= r["y"] <= 430:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("snap east far", m.snap("Ankh-Morpork", 564, 382, "east"))
# also 90 px candidates
print("within 90 eastish")
for r in rooms:
    dx = r["x"] - 564
    dy = r["y"] - 382
    dist = (dx*dx+dy*dy)**0.5
    if dx > 0 and dist <= 90:
        align = dx / dist
        if align >= 0.62:
            print(r["x"], r["y"], round(dist,1), round(align,2), r["kind"], r.get("name"))
img.crop((530, 340, 680, 430)).resize((450, 270), Image.NEAREST).save(r"C:\mud\_am-prouts.png")
