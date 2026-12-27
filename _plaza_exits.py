import quow_map

quow_map.load()
ids = [
    "ea99f3ee43cab7cd205f4c434db47c6001776fd9",
    "aaf8c1a3d999d0c69259fa9fa6b9828854932495",
    "c7f866d6aaffeb4d513d630cdc6ec8b365e22106",
    "c8156d459828a14f85c080678d6025fd3ee0d5d6",
    "4c74df6f615791a23b9d9bd0d0492005543e857b",
]
for room_id in ids:
    room = quow_map._rooms[room_id]
    exits = room.get("exits") or room.get("links") or {}
    print(room_id[:8], room.get("name"), "keys", list(room.keys()))
    print(" exits", exits)
