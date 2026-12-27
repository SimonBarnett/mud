import quow_map

# Find stable / King's Down rooms by scanning names if the API allows.
rooms = []
if hasattr(quow_map, "rooms_on_map"):
    # Ankh map id unknown; try a few
    for map_id in range(0, 50):
        try:
            found = quow_map.rooms_on_map(map_id)
        except Exception:
            continue
        for room in found:
            name = (room.get("name") or room.get("short") or "") + " " + (room.get("room") or "")
            blob = str(room).lower()
            if "stable" in blob or "king's down" in blob or "kings down" in blob:
                rooms.append((map_id, room.get("id") or room.get("room_id"), name[:80], blob[:120]))
print("matches", len(rooms))
for item in rooms[:30]:
    print(item)
