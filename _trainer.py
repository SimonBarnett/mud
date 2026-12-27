"""Shelox shop to Hatchett. No fights, no floor loot. Then advance guild skills."""
import hunt_loop as h


def go(steps: list[str]) -> None:
    for step in steps:
        room = h.latest_room(h.console())
        found = h.exits_of(room)
        if step not in found:
            h.send("look")
            found = h.exits_of(h.latest_room(h.console()))
        if step not in found:
            h.halt(f"missing {step} exits={found}")
        chunk = h.send(step)
        low = chunk.lower()
        if "can't go" in low or "cannot go" in low or "doesn't work" in low:
            h.halt(f"blocked {step}")


def main() -> None:
    go(["north"] + h.TO_TRAINER)
    for skill in h.SKILLS:
        while True:
            chunk = h.send(f"advance {skill}", timeout=20).lower()
            if "you advance" in chunk or "advanced" in chunk:
                h.status(f"advanced {skill}")
                continue
            h.status(f"next {skill}")
            break
    h.status("done")


if __name__ == "__main__":
    main()
