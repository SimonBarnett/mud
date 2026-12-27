import json
import socket
import time
from pathlib import Path

s = socket.create_connection(("127.0.0.1", 8765), timeout=5)
s.settimeout(15)
s.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\n\r\n")
buf = b""
t0 = time.time()
payload = None
while time.time() - t0 < 15:
    chunk = s.recv(65536)
    if not chunk:
        break
    buf += chunk
    if b"data:" in buf and b"\n\n" in buf:
        raw = buf.split(b"\n\n", 1)[0]
        for line in raw.decode("utf-8", "replace").splitlines():
            if line.startswith("data:"):
                payload = json.loads(line[5:].strip())
                break
        if payload:
            break
s.close()
panels = (payload or {}).get("panels") or {}
print("SCORE", (panels.get("score") or "")[:300])
print("INV", (panels.get("inv") or "")[:300])
print("HP", payload.get("hp"), payload.get("xp"), payload.get("street"))
hov = Path(r"C:\mud\hover-panels.json")
print("HOVER", time.strftime("%H:%M:%S", time.localtime(hov.stat().st_mtime)), hov.stat().st_size)
