"""Sample whether the live map stamp follows the hunt."""
import socket
import time
from pathlib import Path

import daftjunk_minimap
import hunt_loop


def live():
    sock = socket.create_connection(("127.0.0.1", 8765), timeout=12)
    sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
    sock.settimeout(12)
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
    stamp = raw[at + 13 : at + 40] if at >= 0 else "?"
    exits = raw[ex : ex + 48] if ex >= 0 else ""
    return stamp.strip().strip(",") + " " + exits


for _ in range(8):
    text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
    block = daftjunk_minimap.room_block(text)
    fix = daftjunk_minimap.locate(text)
    plain = hunt_loop.plain(text[-1200:])
    at = plain.lower().rfind("obvious exit")
    exits = " ".join(plain[at : at + 70].split()) if at >= 0 else "no-exit"
    step = Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-1]
    print(
        step,
        "| fresh",
        f"{fix.get('map')}:{fix.get('x')}:{fix.get('y')}",
        "| live",
        live(),
        "|",
        exits,
        "| block",
        len(block),
        flush=True,
    )
    time.sleep(2)
