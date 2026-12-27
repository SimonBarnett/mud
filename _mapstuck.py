"""Compare the live room, hunt step, and spectator map stamp."""
import socket
from pathlib import Path

import daftjunk_minimap
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
print("DIR", daftjunk_minimap.last_direction(text))
print("BLOCK", " ".join(block.split())[:220])
fix = daftjunk_minimap.locate(text)
print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])

sock = socket.create_connection(("127.0.0.1", 8765), timeout=5)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(5)
data = b""
try:
    while b"map_stamp" not in data and len(data) < 300000:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data += chunk
except Exception as exc:
    print("recv", type(exc).__name__)
sock.close()
raw = data.decode("utf-8", errors="replace")
at = raw.find("map_stamp")
print("LIVE", raw[at : at + 70] if at >= 0 else raw[:200])
ex = raw.find('"exits"')
print("EXITS", raw[ex : ex + 80] if ex >= 0 else "")
