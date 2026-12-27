"""Check whether the spectator still thinks a map walker is running."""
import json
import urllib.request

with urllib.request.urlopen("http://127.0.0.1:8765/fullmap", timeout=8) as resp:
    data = json.loads(resp.read().decode("utf-8", errors="replace"))
print("running", data.get("running"))
print("here", (data.get("here") or {}).get("name"))
print("keys", sorted(data.keys()))
