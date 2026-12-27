from PIL import Image
import daftjunk_minimap as m

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png")
crop = im.crop((600, 560, 760, 740))
crop = crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST)
crop.save(r"C:\mud\_ankh-chrono-south.png")
print("saved", crop.size)
print("circles")
for room in m.rooms("Ankh-Morpork"):
    if 600 <= room["x"] <= 760 and 560 <= room["y"] <= 740:
        print(room["x"], room["y"], room["kind"], room.get("name"))
print("locate", m.locate())
