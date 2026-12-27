"""Show the room before each of the last east moves."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
end = text.lower().rfind("you are already playing")
chunk = text[:end] if end > 0 else text
lines = chunk.splitlines()
idxs = [i for i, line in enumerate(lines) if line.strip() == ">> 'east'"]
for i in idxs[-10:]:
    # room text is before the command; walk back to previous obvious exits
    exits = ""
    brief = ""
    for line in reversed(lines[max(0, i - 30) : i]):
        flat = " ".join(line.split())
        if not exits and "obvious exit" in flat.lower():
            exits = flat
        if not brief and (
            flat.startswith("This is")
            or flat.startswith("Just off")
            or "Sheer Street" in flat
            or "Pseudopolis" in flat
        ):
            brief = flat
        if exits and brief:
            break
    print(brief[:160])
    print(" ", exits)
