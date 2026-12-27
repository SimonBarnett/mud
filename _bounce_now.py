"""Live hunt bounce check. No game commands."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map

ROOT = Path(r"C:\mud")
print("PIDFILE", (ROOT / "mapgo.pid").read_text(encoding="utf-8").strip() if (ROOT / "mapgo.pid").exists() else "missing")
print("STOP", (ROOT / "mapgo.stop").exists())
print("LOGTAIL")
print((ROOT / "mapgo.log").read_text(encoding="utf-8", errors="replace")[-400:])

ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'play_session|spectator|_mapgo|_roommap|_cyclewatch|_qfil' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print("PROCS")
print(ps)

raw = (ROOT / "play-console.txt").read_bytes()[-20000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
print("CONSOLE")
print(plain[-2200:])

quow_map.load()
text = (ROOT / "play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
if not fix.get("room_id"):
    fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("room_id", "name", "x", "y", "map")})
block = daftjunk_minimap.room_block(text)
print("BLOCK")
print(h.plain(block)[-800:] if block else "empty")

dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
here = fix.get("room_id") or ""
print("DEST", quow_map.place_of(dest))
if here:
    print("HERE EXITS", quow_map._exits.get(here))
    print("PATH", quow_map.shortest_path(here, dest))
    room = quow_map._rooms.get(here) or {}
    print("HERE ROOM", room.get("room_short"), room.get("xpos"), room.get("ypos"), room.get("map_id"))

print("TUMP/GRAVEL")
for room_id, room in quow_map._rooms.items():
    short = (room.get("room_short") or "")
    low = short.lower()
    if "tump" in low or "gravel" in low:
        exits = quow_map._exits.get(room_id) or {}
        print(room.get("map_id"), room.get("xpos"), room.get("ypos"), short, room_id, exits)
