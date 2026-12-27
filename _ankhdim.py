import disc_db
import daftjunk_minimap as m

steps = [d for d, _n in disc_db.load_route("Ankh")]
print("steps", len(steps))
for i in range(338, min(356, len(steps))):
    print(i + 1, steps[i])

print("--- rooms near 100-360, 270-370 ---")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 90 <= r["x"] <= 360 and 270 <= r["y"] <= 370:
        print(r["x"], r["y"], r["kind"], r.get("name"))

print("--- snaps ---")
for start, direction in (
    ((116, 312), "east"),
    ((130, 312), "southeast"),
    ((144, 298), "southeast"),
    ((158, 298), "southeast"),
    ((144, 312), "southeast"),
    ((158, 312), "southeast"),
    ((172, 312), "southeast"),
    ((186, 312), "southeast"),
    ((200, 312), "southeast"),
    ((144, 323), "southeast"),
    ((130, 312), "east"),
):
    print(start, direction, m.snap("Ankh-Morpork", start[0], start[1], direction, "circle"))
    print("  any", m.snap("Ankh-Morpork", start[0], start[1], direction, ""))
