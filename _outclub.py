"""East to the Apex courtyard, then north to Esoteric Street."""
import _wayhunt as w

def main() -> None:
    for direction in ("east", "north"):
        chunk = w.h.send(direction)
        if w.blocked(chunk) or "step foot" in chunk.lower():
            print(f"FAULT blocked {direction}")
            return
        print(direction, w.room_note()[:160], flush=True)
    print("OUT", flush=True)

if __name__ == "__main__":
    main()
