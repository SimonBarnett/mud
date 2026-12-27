import quow_map as q

BANK = "faf3b7313a9c3dbd4a75a528230ce2545e689d7f"
POOL = "24a9548b102fa70ee55ea2afcaa683f7d0dabb11"
LOBBY = "d5b54f04904f81f73dbec4da0bd5d263b3910d77"

q.load()

def trace(start, path, label):
    print("===", label, "===")
    rid = start
    room = q._rooms[rid]
    print(0, room["map_id"], room["x"], room["y"], room["name"])
    for i, step in enumerate(path, 1):
        exits = q._exits.get(rid, {})
        nxt = exits.get(step) or exits.get(q.COMPASS.get(step, step) if hasattr(q, "COMPASS") else step)
        # COMPASS may map long names
        if not nxt:
            short = {
                "north": "n", "south": "s", "east": "e", "west": "w",
                "northeast": "ne", "northwest": "nw", "southeast": "se", "southwest": "sw",
                "up": "u", "down": "d",
            }.get(step, step)
            nxt = exits.get(short) or exits.get(step)
        if not nxt:
            print(i, "NO EXIT", step, "from", room["name"], "exits", list(exits))
            return
        rid = nxt
        room = q._rooms[rid]
        print(i, step, room["map_id"], room["x"], room["y"], room["name"])
    print("END", rid)

trace(BANK, q.shortest_path(BANK, POOL), "bank to pool")
trace(POOL, q.shortest_path(POOL, LOBBY), "pool to lobby")
