"""See why the destination hunt found no path. No commands."""
import time
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map

text = h.console()
print("console chars", len(text))
print("console age", round(time.time() - Path(r"C:\mud\play-console.txt").stat().st_mtime, 1))
tail = h.plain(text[-4000:])
print("--- tail ---")
print(tail[-1500:])
fix = daftjunk_minimap.locate(text)
print("daftjunk", {k: fix.get(k) for k in ("map", "x", "y", "room_id", "name")} if isinstance(fix, dict) else fix)
try:
    q = quow_map.locate(text, "", "")
except Exception as exc:
    q = f"error {exc}"
print("quow", q)
dest = "2ff7c7005152e05724c9014132e3059c8b60169c"
start = ""
if isinstance(fix, dict):
    start = fix.get("room_id") or ""
if not start and isinstance(q, dict):
    start = q.get("room_id") or ""
print("start", start)
if start:
    print("path", quow_map.shortest_path(start, dest))
print("idle", "idled out" in tail.lower(), "quit", "do come again" in tail.lower())
