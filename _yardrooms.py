"""Print room briefs after the last Sheer Street east steps."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
# Use the hunt stretch before the disconnect, ending at the halt room.
end = text.lower().rfind("you are already playing")
chunk = text[:end] if end > 0 else text
lines = chunk.splitlines()
# Find the last sequence of east echoes before the halt.
idxs = [i for i, line in enumerate(lines) if line.strip() == ">> 'east'"]
print("east echoes", len(idxs))
for i in idxs[-8:]:
    brief = []
    exits = ""
    for line in lines[i + 1 : i + 25]:
        flat = " ".join(line.split())
        if flat.startswith(">> "):
            break
        if "This is" in flat or "Just off" in flat or flat.startswith("Sheer") or "Pseudopolis" in flat:
            brief.append(flat)
        if "obvious exit" in flat.lower():
            exits = flat
            break
    print("---")
    print(" | ".join(brief)[:220])
    print(exits)
