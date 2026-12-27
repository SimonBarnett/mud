"""Check the spectator page keeps the vitals step bar and drops the map overlay."""
import socket
import urllib.request

page = urllib.request.urlopen("http://127.0.0.1:8765/", timeout=5).read().decode("utf-8", "replace")
print("status page", "Emergency command" in page)
print("huntstep overlay", "huntstep" in page)
print("stepbar", 'id="stepbar"' in page)
print("citymap", 'id="citymap"' in page)

sock = socket.create_connection(("127.0.0.1", 8765), timeout=5)
sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
sock.settimeout(5)
data = b""
try:
    while b"huntstep" not in data and len(data) < 200000:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data += chunk
except Exception as exc:
    print("recv", type(exc).__name__)
sock.close()
text = data.decode("utf-8", errors="replace")
at = text.find("huntstep")
print(text[at : at + 40] if at >= 0 else "no huntstep packet")
