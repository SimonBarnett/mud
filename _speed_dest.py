import quow_map

quow_map.load()
rid = "66cdb7f0e0fd006c472e00abf2fb23348bb74337"
room = quow_map._rooms.get(rid)
print("dest", room)
if room:
    print("exits", quow_map._exits.get(rid))
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") == 1 and room.get("x") == 840 and room.get("y") == 204:
        print("JONAS", room_id, room.get("name"))
