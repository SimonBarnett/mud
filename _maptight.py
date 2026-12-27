"""Read the live room and spectator stamp in one pass."""
import socket
from pathlib import Path

import daftjunk_minimap
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-2500:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 180) : at + 80].split()) if at >= 0 else "no-exit")
fix = daftjunk_minimap.locate(text)
print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))

sock = socket.create_connection(("127.0.0.1", 8765), timeout=12)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(12)
data = b""
while b"map_stamp" not in data and len(data) < 800000:
    chunk = sock.recv(8192)
    if not chunk:
        break
    data += chunk
sock.close()
raw = data.decode("utf-8", errors="replace")
stamp = raw.find("map_stamp")
exits = raw.find('"exits"')
street = raw.find('"street"')
print("LIVE", raw[stamp : stamp + 40])
print("EXITS", raw[exits : exits + 70])
print("STREET", raw[street : street + 50])
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])

text2 = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain2 = hunt_loop.plain(text2[-2500:])
at2 = plain2.lower().rfind("obvious exit")
print("ROOM2", " ".join(plain2[max(0, at2 - 120) : at2 + 70].split()) if at2 >= 0 else "no-exit")
fix2 = daftjunk_minimap.locate(text2)
print("FRESH2", fix2.get("map"), fix2.get("x"), fix2.get("y"), fix2.get("name"))
