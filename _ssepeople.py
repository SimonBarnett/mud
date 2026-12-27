"""Read the first spectator event and print the people list. Sends no game command."""
import json
import socket

sock = socket.create_connection(("127.0.0.1", 8765), 20)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\n\r\n")
sock.settimeout(20)
buf = b""
while b"\n\n" not in buf and b"\r\n\r\n" not in buf[buf.find(b"data:"):] if b"data:" in buf else True:
    chunk = sock.recv(65536)
    if not chunk:
        break
    buf += chunk
    if b"data:" in buf and (buf.endswith(b"\n\n") or b"\n\n" in buf[buf.find(b"data:"):]):
        break
sock.close()
text = buf.decode("utf-8", errors="replace")
at = text.find("data:")
if at < 0:
    raise SystemExit("no sse data")
payload = text[at + 5:].strip().split("\n\n", 1)[0].strip()
data = json.loads(payload)
print("people", data.get("people"))
print("keys", sorted(data))
