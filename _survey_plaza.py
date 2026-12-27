"""Survey the Plaza of Broken Moons and link every walked exit.

Off-plaza rooms are entered, linked, and left at once. Stalls are recorded
and not entered. Nothing is fought.
"""
import hunt_loop as h
import route_graph

NOTE = "Plaza survey 2026-12-17. Exits are linked only when walked."
ORDER = [
    "north", "east", "northeast", "southeast", "south",
    "southwest", "west", "northwest",
]


def body() -> str:
    return h.plain(h.fresh_text(h.console()))


def title(text: str) -> str:
    return route_graph.name_room(text)


def on_plaza(text: str) -> bool:
    prose = " ".join(route_graph.room_sentences(text))
    return "plaza of broken moons" in prose or "of the plaza" in prose


def open_dirs(name: str, found: list[str]) -> list[str]:
    known = {direction for direction, _dest in route_graph.graph().get(name, [])}
    choices = [direction for direction in found if direction not in known and not direction.startswith("enter")]
    choices.sort(key=lambda direction: ORDER.index(direction) if direction in ORDER else 99)
    return choices


def stall_exit(text: str) -> bool:
    low = text.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return False
    return "enter stall" in low[at:at + 180]


def _pending(here: str) -> str:
    """A surveyed plaza room that still has an unlinked compass exit."""
    with route_graph._connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT l.name
            FROM dbo.location l
            JOIN dbo.location_exit e ON e.from_location_id = l.location_id
            WHERE e.to_name IS NULL
              AND e.direction NOT LIKE 'enter%'
              AND (l.name LIKE '%plaza of broken moons%' OR l.notes LIKE 'Plaza survey%')
            """
        )
        rooms = []
        for (name,) in cur.fetchall():
            if not route_graph.usable(name) or name.lower() in route_graph.GENERIC:
                continue
            if name.lower().startswith("queued command"):
                continue
            if name not in rooms:
                rooms.append(name)
    for name in rooms:
        if name != here and route_graph.shortest(here, name) is not None:
            return name
    return ""


def main() -> None:
    h.send("look")
    for _ in range(70):
        text = body()
        found = h.exits_of(text)
        name = title(text)
        if not name or not found:
            h.halt(f"unnamed exits={found}")
        exits = {direction: "" for direction in found}
        if stall_exit(text):
            exits["enter stall"] = ""
        route_graph.save_room(name, exits, NOTE if on_plaza(text) else "")
        choices = open_dirs(name, found)
        h.status(f"here {name} open={choices}")
        if not choices:
            pending = _pending(name)
            if not pending:
                h.status("plaza survey linked")
                return
            h.status(f"return to {pending}")
            h.walk_to(pending)
            continue
        step = choices[0]
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        arrived_text = body()
        arrived = title(arrived_text)
        if not arrived:
            h.halt("arrival unnamed")
        route_graph.save_room(name, {step: arrived}, "")
        back = h.BACK.get(step, "")
        route_graph.save_room(
            arrived,
            {back: name} if back else {},
            NOTE if on_plaza(arrived_text) else "Left at once. Not part of the plaza circuit.",
        )
        h.status(f"link {step} -> {arrived} plaza={on_plaza(arrived_text)}")
        if not on_plaza(arrived_text) and back:
            h.send(back)
            h.status(f"returned {back}")
    h.status("survey stopped after 20 walks")


if __name__ == "__main__":
    main()
