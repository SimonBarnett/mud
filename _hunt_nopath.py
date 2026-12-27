import json
import re
import subprocess
import urllib.request
from pathlib import Path
import quow_map

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)

quow_map.load()
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
print("DEST", quow_map._rooms.get(dest))
print("DEST EXITS", quow_map._exits.get(dest))

with urllib.request.urlopen("http://127.0.0.1:8765/fullmap", timeout=5) as resp:
    data = json.loads(resp.read().decode("utf-8"))
here = data.get("here") or {}
print("HERE", here)
start = here.get("room_id") or ""
if start:
    print("PATH", quow_map.shortest_path(start, dest))

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
at = plain.lower().rfind("obvious exit")
print("ROOM")
print(plain[max(0, at - 500):at + 250])
