import json
import socket

sock = socket.create_connection(("127.0.0.1", 8765), timeout=20)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1:8765\r\nAccept: text/event-stream\r\n\r\n")
sock.settimeout(20)
data = b""
while b"data: " not in data or b"\n\n" not in data.split(b"data: ", 1)[1]:
    chunk = sock.recv(65536)
    if not chunk:
        break
    data += chunk
sock.close()
text = data.decode("utf-8", errors="replace")
payload = text.split("data: ", 1)[1].split("\n\n", 1)[0]
event = json.loads(payload)
panels = event.get("panels", {})
pack = panels.get("pack", "")
print("packReady:", panels.get("packReady"))
print("queued text:", "Queued command" in pack)
print(pack)
