import quow_map as q

BANK = "faf3b7313a9c3dbd4a75a528230ce2545e689d7f"
POOL = "24a9548b102fa70ee55ea2afcaa683f7d0dabb11"
LOBBY = "d5b54f04904f81f73dbec4da0bd5d263b3910d77"
GARDEN = "4a4b6b503809a4c0b5e7d19222cbb52b86387bca"

q.load()
print("bank", q.place_of(BANK))
print("pool", q.place_of(POOL))
print("garden", q.place_of(GARDEN))
print("lobby", q.place_of(LOBBY))

path = q.shortest_path(BANK, POOL)
print("bank->pool", None if path is None else len(path))
print(path)

back = q.shortest_path(POOL, LOBBY)
print("pool->lobby", None if back is None else len(back))
print(back)

print("--- map 10 pishe rooms ---")
for rid, room in q._rooms.items():
    if room["map_id"] == 10:
        name = room["name"].lower()
        if any(w in name for w in ("pishe", "pool", "willow", "slide", "temple", "garden", "altar")):
            print(rid, room["x"], room["y"], room["name"])
