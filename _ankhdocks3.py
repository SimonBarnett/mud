"""Match the walked underdock exits onto AM_Docks glyphs."""
import daftjunk_minimap as m

rooms = m.rooms("AM_Docks")
by = {(r["x"], r["y"]): r for r in rooms}

def kind_at(x, y):
    r = by.get((x, y))
    if not r:
        # nearest within 3
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                r = by.get((x + dx, y + dy))
                if r:
                    return r
        return None
    return r

def neigh(x, y):
    out = {}
    for name, dx, dy in (("n", 0, -14), ("s", 0, 14), ("e", 14, 0), ("w", -14, 0)):
        r = kind_at(x + dx, y + dy)
        if not r:
            out[name] = "-"
        else:
            c = r.get("color")
            if c == (0, 0, 0):
                out[name] = "U"
            elif c == (132, 181, 255):
                out[name] = "~"
            elif c == (132, 132, 132):
                out[name] = "G"
            elif c == (132, 132, 66):
                out[name] = "O"
            else:
                out[name] = r["kind"][0]
    return out

print("missing detections near top-left")
for y in range(6, 120, 14):
    row = []
    for x in range(20, 260, 14):
        r = kind_at(x, y)
        if not r:
            row.append(" .")
        else:
            c = r.get("color")
            row.append({(0, 0, 0): " U", (132, 181, 255): " ~", (132, 132, 132): " G", (132, 132, 66): " O"}.get(c, " ?"))
    print(f"{y:3}", "".join(row))

print("\nblack rooms with west edge / water east")
for r in rooms:
    if r.get("color") != (0, 0, 0):
        continue
    n = neigh(r["x"], r["y"])
    if n["e"] == "~" and n["n"] == "U" and n["s"] == "U":
        print(r["x"], r["y"], n)

print("\nwalk candidates from west strip")
# print neighbors for left black rooms
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if r.get("color") == (0, 0, 0) and r["x"] <= 120 and r["y"] <= 120:
        print(f"{r['x']:3},{r['y']:3}", neigh(r["x"], r["y"]))
