import hunt_loop as h
import daftjunk_minimap as m

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
plain = h.plain(text)
# print arrivals for northeast/east around the jump
for cmd in ("east", "northeast"):
    pass
idx = plain.rfind(">> 'northeast'")
# find the northeast that jumped: search backwards for ladder phrase near recent moves
at = plain.lower().rfind("area below the docks")
print("last below docks", at)
if at >= 0:
    print(plain[max(0, at-500):at+400])
print("==== CURRENT ====")
print(plain[-900:])
print("STAMP", m.stamp(text))
print("FIGHT", h.still_fighting(text))
print("LAND", m.landmark(m.room_block(text)))
