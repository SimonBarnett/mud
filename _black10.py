import re
import hunt_loop as h

SKILLS = (
    "crafts.smithing.black.weapons",
    "crafts.smithing.black.armour",
)
STOP = (
    "lack of experience",
    "lack of money",
    "not enough",
    "don't have enough",
    "do not have enough",
    "cannot afford",
    "can't afford",
    "any further",
    "not at a high enough",
    "what?",
)


def main() -> None:
    for skill in SKILLS:
        gained = 0
        for _ in range(10):
            chunk = h.plain(h.send(f"advance {skill}", timeout=25))
            low = chunk.lower()
            if "you advance" in low:
                match = re.search(r"from (\d+) to (\d+)", low)
                span = f"{match.group(1)}->{match.group(2)}" if match else "up"
                gained += 1
                print(f"UP {skill} {span}", flush=True)
                continue
            print(f"STOP {skill} after {gained}: {' '.join(chunk.split())[-180:]}", flush=True)
            if any(p in low for p in STOP):
                break
            break
        else:
            print(f"DONE {skill} {gained}", flush=True)
    print("FINISHED", flush=True)


if __name__ == "__main__":
    main()
