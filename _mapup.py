"""Wait until the spectator answers, then print the live map stamp."""
import socket
import time
import urllib.request

for _ in range(30):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as resp:
            print("HTTP", resp.status, len(resp.read()))
            break
    except Exception as exc:
        print("WAIT", type(exc).__name__)
        time.sleep(1)
else:
    raise SystemExit("spectator did not answer")

sock = socket.create_connection(("127.0.0.1", 8765), timeout=8)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(8)
data = b""
try:
    while b"map_stamp" not in data and len(data) < 400000:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data += chunk
except Exception as exc:
    print("recv", type(exc).__name__)
sock.close()
raw = data.decode("utf-8", errors="replace")
at = raw.find("map_stamp")
print("LIVE", raw[at : at + 140] if at >= 0 else raw[:200])
