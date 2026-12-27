"""Diagnose the stopped Morpork hunt at Sator Square. No MUD commands."""
import os
import subprocess
import disc_db
import quow_map

print("=== processes ===")
ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
)
print(ps)

print("=== files ===")
for name in ("mapgo.pid", "mapgo.log", "mapgo.stop"):
    path = os.path.join(r"C:\mud", name)
    print(name, "exists" if os.path.exists(path) else "missing")
    if os.path.exists(path) and name != "mapgo.log":
        print(open(path, encoding="utf-8", errors="replace").read())

print("=== route meta ===")
print(disc_db.route_meta("Morpork"))
steps = disc_db.load_route("Morpork")
print("steps", len(steps))
for i in range(28, 70):
    d, note = steps[i]
    print(f"{i+1} {d} | {note[:120]}")

print("=== quow sator north edge ===")
rooms = quow_map.rooms_on_map(1)
# Ankh-Morpork Sator Square is roughly x 980-1100, y 600-680
near = [r for r in rooms if 980 <= r.get("x", r.get("xpos", -1)) <= 1100 and 600 <= r.get("y", r.get("ypos", -1)) <= 680]
print("near count", len(near), "sample keys", list(rooms[0].keys()) if rooms else None)
for r in sorted(near, key=lambda z: (z.get("y", z.get("ypos", 0)), z.get("x", z.get("xpos", 0)))):
    rid = r.get("id") or r.get("room_id")
    x = r.get("x", r.get("xpos"))
    y = r.get("y", r.get("ypos"))
    short = (r.get("short") or r.get("room_short") or "")[:70]
    exits = r.get("exits")
    print(f"{x},{y} {short} exits={exits} id={rid}")
