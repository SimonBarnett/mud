import area_locations

saved, links = area_locations.record_history()
print("places", saved, "links", links)
path, store, expected = area_locations.route_to_store()
print("store", store)
print("steps", None if path is None else len(path))
if path:
    print(" ".join(path))
    room = area_locations.current_room(area_locations.CONSOLE.read_text(encoding="utf-8", errors="replace"))
    print("here", area_locations.room_key(room)[0], area_locations.room_key(room)[2])
    print("store key", expected[-1][0], expected[-1][2])
