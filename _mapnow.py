from pathlib import Path
import json
import urllib.request
import daftjunk_minimap

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
fix = daftjunk_minimap.locate(text)
print("BLOCK", " ".join(block.split())[:300])
print("FIX", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("STAMP", daftjunk_minimap.stamp(text))
try:
    with urllib.request.urlopen("http://127.0.0.1:8765/events", timeout=8) as resp:
        # read a little of the SSE
        data = resp.read(4000).decode("utf-8", "replace")
    print("EVENTS", data[:500])
except Exception as exc:
    print("EVENTS_ERR", type(exc).__name__, exc)
