"""See why the live map stamp lags the fresh Quow placement."""
import socket
import time
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

quow_map.load()


def rooms_at(x, y):
    hits = []
    for room_id, room in quow_map._rooms.items():
        if room["map_id"] == 1 and room["x"] == x and room["y"] == y:
            hits.append((room_id, room["name"], sorted(quow_map._exits.get(room_id, {}))))
    return hits


def live():
    sock = socket.create_connection(("127.0.0.1", 8765), timeout=8)
    sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
    sock.settimeout(8)
    data = b""
    try:
        while b"map_stamp" not in data and len(data) < 400000:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
    except Exception as exc:
        sock.close()
        return type(exc).__name__
    sock.close()
    raw = data.decode("utf-8", errors="replace")
    at = raw.find("map_stamp")
    ex = raw.find('"exits"')
    return raw[at : at + 36] + " " + raw[ex : ex + 70]


text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-20000:])
moves = []
import re
for match in re.finditer(r">> '([^']+)'", plain):
    cmd = match.group(1).strip().lower()
    if cmd in daftjunk_minimap.STEP or cmd in ("up", "down", "out", "in"):
        moves.append(cmd)
print("MOVES", moves[-16:])
print("DIR", daftjunk_minimap.last_direction(text))
block = daftjunk_minimap.room_block(text)
print("BLOCK", " ".join(block.split())[:160])
fix = daftjunk_minimap.locate(text)
print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"), fix.get("room_id"))
print("AT1152", rooms_at(1152, 774))
print("AT1208", rooms_at(1208, 774))
print("LIVE1", live())
time.sleep(3)
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
print("FRESH2", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("LIVE2", live())
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-4:])
