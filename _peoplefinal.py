import json
import pathlib
import urllib.request

import spectator

text = pathlib.Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
lines = text.splitlines()
print("=== last movement lines ===")
for line in lines[-80:]:
    if any(w in line.lower() for w in ("leave", "arrive", "bodyguard", "banker")):
        print(repr(line))

print("source people", spectator.room_people(text))

with urllib.request.urlopen("http://127.0.0.1:8765/events", timeout=8) as resp:
    buf = b""
    while b"\n\n" not in buf:
        chunk = resp.read(1)
        if not chunk:
            break
        buf += chunk
data = None
for line in buf.decode("utf-8", "replace").splitlines():
    if line.startswith("data:"):
        data = json.loads(line[5:].strip())
print("live people", None if data is None else data.get("people"))

cases = {
    "leave northwest": """
obvious exits: northwest, southeast and west.
> A dreamy banker, a troll bodyguard and two bodyguards arrive from the
northwest.
The dreamy banker, the troll bodyguard and two bodyguards leave northwest.
""",
    "leave southeast after return": """
obvious exits: northwest, southeast and west.
The dreamy banker, the troll bodyguard and two bodyguards leave northwest.
A dreamy banker, a troll bodyguard and two bodyguards arrive from the
northwest.
The dreamy banker, the troll bodyguard and two bodyguards leave southeast.
""",
    "returned and still here": """
obvious exits: northwest, southeast and west.
The dreamy banker, the troll bodyguard and two bodyguards leave northwest.
A dreamy banker, a troll bodyguard and two bodyguards arrive from the
northwest.
""",
    "single leave direction": """
obvious exits: north and south.
A junior postman is standing here.
The junior postman leaves southeast.
""",
}
for name, sample in cases.items():
    print(name, spectator.room_people(sample))
