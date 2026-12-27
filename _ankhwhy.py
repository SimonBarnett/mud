import hunt_loop as h
import daftjunk_minimap as m

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
plain = h.plain(text)
idx = plain.rfind(">> 'west'")
# find the west that arrived at underdocks named room after 146
# print last 3 west arrivals
positions = []
start = 0
while True:
    at = plain.find(">> 'west'", start)
    if at < 0:
        break
    positions.append(at)
    start = at + 1
for at in positions[-4:]:
    print("====", at)
    print(plain[at : at + 900])
    print()
print("LOCATE", m.stamp(text))
print("FIGHT", h.still_fighting(text))
print("TAIL ROOM")
print(plain[-700:])
