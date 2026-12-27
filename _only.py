"""Take the one exit that is not the way we came. Stop at a branch."""
import disc_db
import hunt_loop as h
import route_graph
from _circhunt import BACK, fresh_room
from _hop import body, fight
from _westend import inside, room_name, shop_door, skip, store

ROUTE = "lolinda-to-sartorn"


def load() -> list[tuple[str, str]]:
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [(row[0], row[1] or "") for row in cur.fetchall()]


def sentence(room: str) -> str:
    low = body(room)
    at = low.lower().find("endless street")
    if at < 0:
        return room_name(room)
    return low[at:].split(".")[0].strip()


def main() -> None:
    steps = load()
    came = steps[-1][0] if steps else "west"
    prev = ""
    forced = ""
    for _ in range(40):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        name = room_name(room)
        if prev and came:
            route_graph.save_room(prev, {came: name})
        if inside(room):
            store(steps)
            print("ARRIVED", flush=True)
            print(sentence(room), flush=True)
            return
        if "lolinda" not in room.lower() and "sartorn" not in room.lower():
            fight(room)
            room = fresh_room()
        found = h.exits_of(room)
        back = BACK.get(came, "")
        forward = [d for d in found if d != back and d not in ("up", "down")]
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(found), "back", back, flush=True)
        if forced and forced in found:
            step = forced
            forced = ""
        elif len(forward) != 1:
            store(steps)
            print("BRANCH", " ".join(forward), flush=True)
            return
        else:
            step = forward[0]
            if skip(room, step):
                store(steps)
                print("BRANCH blocked", step, flush=True)
                return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            store(steps)
            h.halt(f"blocked {step}")
        steps.append((step, name[:160]))
        store(steps)
        print(len(steps), step, flush=True)
        came = step
        prev = name
    store(steps)
    print("HALT long", flush=True)


if __name__ == "__main__":
    main()
