import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# last 8 movement echoes
moves = list(re.finditer(r">> '(north|south|east|west|northeast|northwest|southeast|southwest)'", plain))
print("MOVE COUNT", len(moves))
for m in moves[-8:]:
    chunk = plain[m.start():m.start()+700]
    exits = ""
    for line in chunk.splitlines():
        if "obvious exit" in line or line.strip().startswith("northwest") or "Hide Park" in line or "Dragon" in line or "Nonesuch" in line:
            exits += line.strip() + " | "
    print(m.group(1), exits[:240])
