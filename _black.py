import re
import hunt_loop as h

SKILL = "crafts.smithing.black"


def main() -> None:
    gained = 0
    for _ in range(10):
        chunk = h.plain(h.send(f"advance {SKILL}", timeout=25))
        low = chunk.lower()
        if "you advance" in low:
            match = re.search(r"from (\d+) to (\d+)", low)
            span = f"{match.group(1)}->{match.group(2)}" if match else "up"
            gained += 1
            print(f"UP {span}", flush=True)
            continue
        print(f"STOP after {gained}: {' '.join(chunk.split())[-200:]}", flush=True)
        return
    print(f"DONE {gained}", flush=True)


if __name__ == "__main__":
    main()
