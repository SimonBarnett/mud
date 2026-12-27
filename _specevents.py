"""Read one spectator event and show whether the live shop is in it."""
import json
import time
import urllib.request

t0 = time.time()
req = urllib.request.Request("http://127.0.0.1:8765/events")
with urllib.request.urlopen(req, timeout=15) as resp:
    buf = b""
    while b"\n\n" not in buf and time.time() - t0 < 12:
        piece = resp.read(65536)
        if not piece:
            break
        buf += piece
print("SECS", round(time.time() - t0, 2), "BYTES", len(buf))
text = buf.decode("utf-8", "replace")
line = ""
for raw in text.splitlines():
    if raw.startswith("data: "):
        line = raw[6:]
        break
print("DATALEN", len(line))
try:
    payload = json.loads(line)
except Exception as err:
    print("JSON", err)
    print(text[:300])
    raise SystemExit
print("KEYS", sorted(payload.keys()))
log = payload.get("log") or ""
print("LOGCHARS", len(log))
print("HAS_SHOP", "swish little shop" in log)
print("HAS_FINGER", "finger netassasin" in log or "netassasin" in log)
print("HAS_TUMP", "wanders through the Tump" in log)
plain = log.replace("<br>", "\n")
# strip tags roughly
import re
plain = re.sub(r"<[^>]+>", "", plain)
print("---LOG TAIL---")
print(plain[-700:])
print("HUNTSTEP", payload.get("huntstep"))
print("PENDING", payload.get("pending") or payload.get("queued"))
