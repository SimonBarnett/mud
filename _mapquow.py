"""Look up Quow rooms near the live spectator stamp and Hopper west end."""
import quow_map

quow_map.load()
want = {(1054, 746), (1012, 634), (1068, 634)}
print("STAMP HITS")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") == 1 and (room.get("x"), room.get("y")) in want:
        print(room_id, room.get("x"), room.get("y"), room.get("short"))
print("HOPPER")
for room_id, room in quow_map._rooms.items():
    short = (room.get("short") or "").lower()
    if "hopper" in short and "west" in short:
        print(room_id, room.get("map_id"), room.get("x"), room.get("y"), room.get("short"))
