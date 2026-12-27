import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = (room.get("name") or "").lower()
    if "southeast corner of the plaza" in name or name == "southeast corner of the plaza":
        print("CORNER", room_id, room.get("name"), sorted(quow_map._exits.get(room_id, {})))
        nw = quow_map._exits.get(room_id, {}).get("nw")
        print(" nw", nw, quow_map._rooms.get(nw, {}).get("name"))

print("--- who exits se to a plaza corner ---")
for room_id, exits in quow_map._exits.items():
    dest = exits.get("se")
    if not dest:
        continue
    dname = (quow_map._rooms.get(dest, {}).get("name") or "").lower()
    if "southeast corner of the plaza" in dname:
        print(room_id, quow_map._rooms[room_id].get("name"), "->", dname)
