import json
import re
import subprocess
import urllib.request
from pathlib import Path
import daftjunk_minimap
import quow_map

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo|_hunt_dest|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)
text = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("map", "x", "y", "name", "room_id")})
block = daftjunk_minimap.room_block(text)
print("BLOCK TAIL")
print((block or "")[-400:])
quow_map.load()
placed = quow_map.locate(text, block, lambda _t: daftjunk_minimap.arrival_command(block, text)) if block else None
print("PLACED", placed)
try:
    with urllib.request.urlopen("http://127.0.0.1:8765/fullmap", timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print("SPEC", data.get("here"))
except Exception as exc:
    print("SPEC FAIL", exc)
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
start = (fix.get("room_id") or "")
print("PATH FROM FIX", quow_map.shortest_path(start, dest) if start else None)
