"""Confirm the live Ankh stamp changes with the hunt."""
import socket
import time
import urllib.request
from pathlib import Path

import daftjunk_minimap

for _ in range(25):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as resp:
            print("HTTP", resp.status)
            break
    except Exception:
        time.sleep(1)
else:
    raise SystemExit("spectator down")


def live():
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
        sock.close()
        return type(exc).__name__
    sock.close()
    raw = data.decode("utf-8", errors="replace")
    at = raw.find("map_stamp")
    st = raw.find('"street"')
    return (raw[at + 13 : at + 42] if at >= 0 else "?") + " " + (raw[st : st + 42] if st >= 0 else "")


seen = []
for _ in range(10):
    text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
    fix = daftjunk_minimap.locate(text)
    step = Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-1]
    stamp = live()
    line = f"{step} | fresh {fix.get('map')}:{fix.get('x')}:{fix.get('y')} {fix.get('name')} | live {stamp}"
    print(line, flush=True)
    seen.append(stamp)
    time.sleep(2)

ankh = sum(1 for item in seen if "Ankh-Morpork" in item)
print("ANKH", ankh, "OF", len(seen), "UNIQUE", len(set(seen)))
