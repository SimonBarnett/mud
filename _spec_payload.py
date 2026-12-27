import json
import re
import socket
import time
from pathlib import Path

s = socket.create_connection(("127.0.0.1", 8765), timeout=5)
s.settimeout(25)
s.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\nConnection: close\r\n\r\n")
buf = b""
t0 = time.time()
events = []
try:
    while time.time() - t0 < 25 and len(events) < 2:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
        while b"\n\n" in buf:
            raw, buf = buf.split(b"\n\n", 1)
            if b"data:" in raw:
                events.append(raw)
                print("EVENT", len(events), "at", round(time.time() - t0, 2), "bytes", len(raw))
except Exception as exc:
    print("ERR", type(exc).__name__, exc, "bytes", len(buf), "events", len(events))
s.close()

if not events:
    print("NO EVENT")
    raise SystemExit(1)

# parse first data line
text = events[0].decode("utf-8", "replace")
data_line = ""
for line in text.splitlines():
    if line.startswith("data:"):
        data_line = line[5:].strip()
        break
print("DATA_LEN", len(data_line))
try:
    payload = json.loads(data_line)
except Exception as exc:
    print("JSON_FAIL", exc)
    print(data_line[:300])
    raise SystemExit(1)

print("KEYS", sorted(payload)[:30])
log = payload.get("log") or payload.get("text") or ""
if not log and isinstance(payload.get("panels"), dict):
    print("PANEL_KEYS", list(payload["panels"])[:20])
# find log-like fields
for key, val in payload.items():
    if isinstance(val, str) and len(val) > 200:
        print("STR", key, len(val))
    elif isinstance(val, dict):
        for k2, v2 in val.items():
            if isinstance(v2, str) and len(v2) > 200:
                print("STR", key + "." + k2, len(v2))

plain = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", plain).replace("39;49m", "")
print("CONSOLE_TAIL")
print(plain[-400:])
print("CON_MTIME", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\play-console.txt").stat().st_mtime)))
print("NOW", time.strftime("%H:%M:%S"))

# search payload for a recent console phrase
tail_phrase = "Aunty Gwaulind"
blob = json.dumps(payload)
print("payload has Aunty", tail_phrase in blob)
print("payload has lead dobin", "lead dobin" in blob)
print("payload has consider", "consider" in blob.lower())
