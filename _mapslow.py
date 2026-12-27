"""Time how long the spectator takes to emit one map event."""
import socket
import time
from pathlib import Path

t0 = time.perf_counter()
sock = socket.create_connection(("127.0.0.1", 8765), timeout=30)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(30)
data = b""
try:
    while b"map_stamp" not in data and len(data) < 800000:
        chunk = sock.recv(8192)
        if not chunk:
            break
        data += chunk
except Exception as exc:
    print("recv", type(exc).__name__)
sock.close()
print("EVENT_S", round(time.perf_counter() - t0, 3), "BYTES", len(data))
raw = data.decode("utf-8", errors="replace")
at = raw.find("map_stamp")
print("LIVE", raw[at : at + 150] if at >= 0 else raw[:180])
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
