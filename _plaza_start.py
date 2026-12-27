import quow_map

quow_map.load()
cands = [
    "b0a7b4b544ca4faddfc0d5695a7e9f9bb544316b",
    "ea99f3ee43cab7cd205f4c434db47c6001776fd9",
    "aaf8c1a3d999d0c69259fa9fa6b9828854932495",
    "4c74df6f615791a23b9d9bd0d0492005543e857b",
]
for room_id in cands:
    se = quow_map._exits.get(room_id, {}).get("se")
    dest = quow_map._rooms.get(se, {})
    print(room_id[:8], quow_map._rooms[room_id]["name"], "se->", dest.get("name"), se)

# southeast corner rooms
print("--- corners ---")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") == 1 and "southeast corner" in (room.get("name") or "").lower():
        nw = quow_map._exits.get(room_id, {}).get("nw")
        print(room_id, room.get("name"), "nw->", quow_map._rooms.get(nw, {}).get("name"), nw)
        path = quow_map.shortest_path(nw, "271ca7f16fc1e8eabcb1855adce972e291671c76") if nw else None
        print(" pathlen", None if path is None else len(path))
        print(" path", path)
