import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
# Filigree area from memory: street near 631,798. Search a wider box.
near = [r for r in rooms if 560 <= r["x"] <= 820 and 740 <= r["y"] <= 860]
near.sort(key=lambda r: (r["y"], r["x"]))
print("near", len(near))
for r in near:
    name = r.get("name") or ""
    if name or r["kind"] != "circle":
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} {name}")
print("--- circles ---")
for r in near:
    if r["kind"] == "circle":
        print(f"{r['x']:4} {r['y']:4}")

# current locate
import hunt_loop as h
fix = m.locate(h.console())
print("LOCATE", fix)
block = m.room_block(h.console())
print("LANDMARK", m.landmark(block))
print("SHOP", m.shop_match("Ankh-Morpork", block))
print("BLOCK", " ".join(block.split())[:300])
