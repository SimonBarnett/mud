import quow_map

quow_map.load()
bridge = "a4a00bc993f97216ace642c94f4bf7cb5ced3764"
print("BRIDGE", quow_map._rooms.get(bridge))
print("EXITS", quow_map._exits.get(bridge))
south = (quow_map._exits.get(bridge) or {}).get("south")
print("SOUTH", south, quow_map._rooms.get(south) if south else None)
if south:
    print("SOUTH EXITS", quow_map._exits.get(south))

# rooms whose name mentions airy or mahogany or tip jar unlikely
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if "airy" in name or "lanfear" in name:
        print("NAME", room_id, room)

# crater: print descriptions? rooms have name only
print("--- middle plaza exits ---")
for rid in (
    "ea99f3ee43cab7cd205f4c434db47c6001776fd9",
    "aaf8c1a3d999d0c69259fa9fa6b9828854932495",
    "4c74df6f615791a23b9d9bd0d0492005543e857b",
    "c8156d459828a14f85c080678d6025fd3ee0d5d6",
    "c7f866d6aaffeb4d513d630cdc6ec8b365e22106",
):
    print(rid, quow_map._rooms[rid]["name"], quow_map._rooms[rid]["x"], quow_map._rooms[rid]["y"])
