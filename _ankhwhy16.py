import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print(" ".join(block.split())[:500])
print("LAND", m.landmark(block))
print("STAMP", m.stamp(text))
print("SNAP", m.snap("Ankh-Morpork", 620, 424, "northeast", m.prefer_kind(block)))
print("FIGHT", h.still_fighting(text))
