import re
from pathlib import Path

import hunt_loop
import room_map

for path in (Path(r"C:\mud\play-console-before-restart.txt"), Path(r"C:\mud\play-console.txt")):
    if not path.exists():
        print("missing", path)
        continue
    text = hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace"))
    print(path.name, "holbrook", text.lower().count("holbrook"), "pigsty", text.lower().count("pigsty"))
    at = text.lower().find("holbrook")
    if at >= 0:
        print(text[max(0, at - 300): at + 250])
        print("---")

# Parsed rooms whose exits are only west and brief mentions store-like words
text = ""
for path in (Path(r"C:\mud\play-console-before-restart.txt"), Path(r"C:\mud\play-console.txt")):
    if path.exists():
        text += hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace")) + "\n"
shown = 0
for part in re.split(r"(?m)^>> ", text):
    room = room_map.room_from_block(part)
    if not room:
        continue
    exits = " ".join(room["exits"].lower().split())
    brief = " ".join(room["brief"].split())
    low = brief.lower()
    if exits == "west" and any(word in low for word in ("store", "shop", "counter", "holbrook", "pigsty")):
        print("WEST", brief[:140])
        shown += 1
        if shown >= 8:
            break
print("west shop rooms shown", shown)
