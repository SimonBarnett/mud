import json
import socket
import time

s = socket.create_connection(("127.0.0.1", 8765), timeout=5)
s.settimeout(20)
s.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\n\r\n")
buf = b""
t0 = time.time()
while time.time() - t0 < 20:
    chunk = s.recv(65536)
    if not chunk:
        break
    buf += chunk
    if b"data:" in buf and b"\n\n" in buf:
        raw = buf.split(b"\n\n", 1)[0]
        for line in raw.decode("utf-8", "replace").splitlines():
            if line.startswith("data:"):
                payload = json.loads(line[5:].strip())
                print("HUNTSTEP", payload.get("huntstep"))
                print("STREET", payload.get("street"))
                s.close()
                raise SystemExit(0)
s.close()
print("NO EVENT")
