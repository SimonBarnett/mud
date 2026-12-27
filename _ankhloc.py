import time
import daftjunk_minimap as m

t = time.time()
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("read", round(time.time() - t, 3), "len", len(text))
t = time.time()
print("rooms", len(m.rooms("AM_Docks")), round(time.time() - t, 3))
t = time.time()
fix = m.locate(text)
print("locate1", fix.get("map"), fix.get("x"), fix.get("y"), round(time.time() - t, 3))
t = time.time()
fix = m.locate(text)
print("locate2", fix.get("map"), fix.get("x"), fix.get("y"), round(time.time() - t, 3))
t = time.time()
png = m.crop_png(text)
print("crop", len(png), round(time.time() - t, 3))
