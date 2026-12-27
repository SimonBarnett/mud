"""Detect every Daftjunk map room and store its coordinate."""
import daftjunk_rooms as dr

counts = dr.fill_all()
bad = False
for name in dr.MAPS:
    rooms = dr.rooms_for(name)
    stored = dr.load_rooms(name)
    detected = {(int(room["x"]), int(room["y"])) for room in rooms}
    saved = {(int(room["x"]), int(room["y"])) for room in stored}
    missing_xy = [room for room in stored if room["x"] is None or room["y"] is None]
    print(
        f"CHECK {name}: rooms_for {len(detected)} db {len(saved)} "
        f"missing_xy {len(missing_xy)} extra {len(saved - detected)} absent {len(detected - saved)}"
    )
    if len(detected) != len(saved) or missing_xy or saved != detected:
        bad = True
if bad:
    raise SystemExit(1)
print("DONE")
print(counts)
