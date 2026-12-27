"""Compare spectator stamp, fresh placement, and the live room together."""
import socket
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

quow_map.load()


def name_at(x, y):
    hits = []
    for room in quow_map._rooms.values():
        if room["map_id"] == 1 and room["x"] == x and room["y"] == y:
            hits.append(room["name"])
    return hits


def live():
    sock = socket.create_connection(("127.0.0.1", 8765), timeout=15)
    sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
    sock.settimeout(15)
    data = b""
    try:
        while b"map_stamp" not in data and len(data) < 800000:
            chunk = sock.recv(8192)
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
    st = raw.find('"street"')
    return raw[at : at + 34] + " | " + raw[ex : ex + 55] + " | " + raw[st : st + 36]


text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
fix = daftjunk_minimap.locate(text)
plain = hunt_loop.plain(text[-1800:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 160) : at + 70].split()) if at >= 0 else "no-exit")
print("BLOCK", len(block), "DIR", daftjunk_minimap.last_direction(text))
print("FRESH", fix.get("x"), fix.get("y"), fix.get("name"), name_at(fix.get("x"), fix.get("y")))
print("LIVE", live())
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
print("NAMES", "1278,886", name_at(1278, 886), "1334,732", name_at(1334, 732))
