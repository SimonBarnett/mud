"""Fix worn armour at the forge."""
import hunt_loop as h

NAMES = (
    "helm",
    "hauberk",
    "greaves",
    "boots",
    "gloves",
    "breeches",
    "cloak",
)


def main() -> None:
    for name in NAMES:
        chunk = h.plain(h.send(f"fix {name}", timeout=20))
        line = " ".join(chunk.split())
        start = line.lower().rfind(">> ")
        print(line[start:start + 280] if start >= 0 else line[-280:], flush=True)


if __name__ == "__main__":
    main()
