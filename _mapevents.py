"""Read the first spectator event, allowing the first console scan to finish."""
import socket
import time
from pathlib import Path

import daftjunk_minimap

deadline = time.time() + 40
last = ""
while time.time() < deadline:
    sock = socket.create_connection(("127.0.0.1", 8765), timeout=20)
    sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
    sock.settimeout(20)
    data = b""
    try:
        while b"map_stamp" not in data and len(data) < 800000:
            chunk = sock.recv(8192)
            if not chunk:
                break
            data += chunk
    except Exception as exc:
        last = type(exc).__name__
    sock.close()
    raw = data.decode("utf-8", errors="replace")
    at = raw.find("map_stamp")
    if at >= 0:
        print("LIVE", raw[at : at + 160])
        text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
        fix = daftjunk_minimap.locate(text)
        print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
        print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
        break
    print("WAIT", last, len(data))
    time.sleep(1)
else:
    raise SystemExit("no map_stamp")
