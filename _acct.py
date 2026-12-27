import json
import pathlib
import urllib.request

import hunt_loop
import spectator

text = pathlib.Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text)
print("people", spectator.room_people(text))
at = plain.lower().rfind("obvious exit")
print("--- room ---")
print(plain[max(0, at - 900): at + 400])
print("--- last accountant lines ---")
lines = [line for line in plain.splitlines() if "accountant" in line.lower()]
for line in lines[-15:]:
    print(line)

with urllib.request.urlopen("http://127.0.0.1:8765/events", timeout=8) as resp:
    buf = b""
    while b"\n\n" not in buf:
        chunk = resp.read(1)
        if not chunk:
            break
        buf += chunk
for line in buf.decode("utf-8", "replace").splitlines():
    if line.startswith("data:"):
        data = json.loads(line[5:].strip())
        print("live people", data.get("people"))
        break
