import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
plain = h.plain(text)
idx = plain.rfind(">> 'north'")
print(plain[idx:idx+1800])
print("LAST DIR", m.last_direction(text))
print("BLOCK START", m.room_block(text)[:200])
print("STAMP", m.stamp(text))
