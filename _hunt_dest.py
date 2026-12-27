"""Identify the failed hunt destination. No commands."""
import quow_map

room_id = "2ff7c7005152e05724c9014132e3059c8b60169c"
quow_map.load()
print(quow_map.place_of(room_id))
print("exits", sorted(quow_map._exits.get(room_id, {})))
