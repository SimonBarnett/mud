"""Draw the worn weapons and fix every weapon at the forge."""
import hunt_loop as h


def show(cmd: str) -> str:
    chunk = h.plain(h.send(cmd, timeout=25))
    print(chunk[-500:], flush=True)
    print("---", flush=True)
    return chunk.lower()


def main() -> None:
    show("draw cutlass")
    show("draw club")
    for name in ("cutlass", "club"):
        show(f"fix {name}")
    show("get foil from backpack")
    show("fix foil")
    show("put foil in backpack")
    show("get cutlass from backpack")
    show("fix cutlass")
    show("put cutlass in backpack")
    show("sheathe cutlass")
    h.club_ready()


if __name__ == "__main__":
    main()
