import json
import re
import socket
import time
from pathlib import Path

s = socket.create_connection(("127.0.0.1", 8765), timeout=5)
s.settimeout(20)
s.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\nConnection: close\r\n\r\n")
buf = b""
t0 = time.time()
payload = None
while time.time() - t0 < 20:
    chunk = s.recv(65536)
    if not chunk:
        break
    buf += chunk
    if b"\n\n" in buf and b"data:" in buf:
        raw, _rest = buf.split(b"\n\n", 1)
        for line in raw.decode("utf-8", "replace").splitlines():
            if line.startswith("data:"):
                payload = json.loads(line[5:].strip())
                break
        if payload:
            break
s.close()
if not payload:
    print("NO PAYLOAD")
    raise SystemExit(1)

log = payload.get("log") or ""
plain_log = re.sub(r"<[^>]+>", "", log)
plain_log = re.sub(r"\s+", " ", plain_log)
print("STREET", payload.get("street"))
print("STAMP", payload.get("map_stamp"))
print("PENDING", payload.get("pending"))
print("LOG_TAIL")
print(plain_log[-700:])

con = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
con = re.sub(r"\x1b\[[0-9;]*m", "", con).replace("39;49m", "")
print("CONSOLE_TAIL")
print(re.sub(r"\s+", " ", con[-500:]))
print("LOG_HAS_CUBBY", "cubby hole" in plain_log.lower())
print("LOG_HAS_JONAS", "jonas" in plain_log.lower())
print("LOG_HAS_PACK SADDLE", "pack saddle" in plain_log.lower())
print("CON_MTIME", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\play-console.txt").stat().st_mtime)))
print("NOW", time.strftime("%H:%M:%S"))
