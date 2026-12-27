import json
import urllib.request

with urllib.request.urlopen("http://127.0.0.1:8765/fullmap", timeout=5) as resp:
    data = json.loads(resp.read().decode("utf-8"))
here = data.get("here") or {}
print("MAP", data.get("map"))
print("HERE", json.dumps(here, indent=2)[:1500])
print("MSG", data.get("message"))
