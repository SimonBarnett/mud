"""Advance the street-monster skills at Hatchett until each one stops."""
import hunt_loop as h

SKILLS = (
    "fighting.special.weapon",
    "fighting.special.tactics",
    "fighting.defence.parrying",
    "fighting.melee.sword",
)


def main():
    for skill in SKILLS:
        gained = 0
        for _ in range(80):
            chunk = h.send(f"advance {skill}", timeout=25).lower()
            if "you advance" in chunk:
                gained += 1
                continue
            h.status(f"stop {skill} after {gained}")
            break
        else:
            h.status(f"cap {skill} after {gained}")
    h.send("score", timeout=25)
    h.send("skills", timeout=25)


if __name__ == "__main__":
    main()
