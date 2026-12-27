"""Find Quow ids for Lanfear atrium and nearby New Bridge. No MUD commands."""
import subprocess
import quow_map

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|_qfil\\.py|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)

quow_map.load()
print("ROOMS", len(quow_map._rooms))
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if "atrium" in name or "lanfear" in name or "new bridge" in name or "holofernes" in name:
        print(f"{room_id} map={room.get('map_id')} {room.get('x')},{room.get('y')} {room.get('name')}")

print("--- plaza crater candidates ---")
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if "broken moon" in name or "plaza" in name:
        if room.get("map_id") == 1:
            print(f"{room_id} {room.get('x')},{room.get('y')} {room.get('name')}")
