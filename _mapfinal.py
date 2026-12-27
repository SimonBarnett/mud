"""Confirm the live stamp, room, and minimap image agree."""
import socket
import urllib.request
from pathlib import Path

import daftjunk_minimap
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
fix = daftjunk_minimap.locate(text)
plain = hunt_loop.plain(text[-1600:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 140) : at + 60].split()) if at >= 0 else "no-exit")
print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("BLOCK", len(block))

sock = socket.create_connection(("127.0.0.1", 8765), timeout=15)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(15)
data = b""
while b"map_stamp" not in data and len(data) < 800000:
    chunk = sock.recv(8192)
    if not chunk:
        break
    data += chunk
sock.close()
raw = data.decode("utf-8", errors="replace")
at = raw.find("map_stamp")
print("LIVE", raw[at : at + 120])
with urllib.request.urlopen("http://127.0.0.1:8765/minimap.png", timeout=15) as resp:
    png = resp.read()
print("PNG", resp.status, len(png), png[:8])
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
