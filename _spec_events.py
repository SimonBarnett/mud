"""See whether spectator /events is still pushing updates."""
import socket
import subprocess
import time
from pathlib import Path

def cpu():
    r = subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
         "Get-Process -Id 12336 | ForEach-Object { '{0}|{1}' -f [int]$_.CPU, $_.WorkingSet64 }"],
        capture_output=True, text=True, errors="replace", creationflags=0x08000000,
    )
    return r.stdout.strip()

print("CPU_A", cpu(), time.strftime("%H:%M:%S"))
time.sleep(3)
print("CPU_B", cpu(), time.strftime("%H:%M:%S"))
con = Path(r"C:\mud\play-console.txt")
print("CON", con.stat().st_size, time.strftime("%H:%M:%S", time.localtime(con.stat().st_mtime)))
hov = Path(r"C:\mud\hover-panels.json")
print("HOVER", hov.stat().st_size, time.strftime("%H:%M:%S", time.localtime(hov.stat().st_mtime)))

# raw SSE read
s = socket.create_connection(("127.0.0.1", 8765), timeout=5)
s.settimeout(20)
req = b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\nAccept: text/event-stream\r\nConnection: close\r\n\r\n"
t0 = time.time()
s.sendall(req)
buf = b""
got_data = False
try:
    while time.time() - t0 < 20:
        chunk = s.recv(4096)
        if not chunk:
            break
        buf += chunk
        if b"data:" in buf:
            got_data = True
            break
except Exception as exc:
    print("EVENTS_ERR", type(exc).__name__, exc, f"{time.time()-t0:.2f}s", "bytes", len(buf))
else:
    print("EVENTS", "data" if got_data else "no-data", f"{time.time()-t0:.2f}s", "bytes", len(buf))
print(buf[:180])
s.close()
print("CON2", con.stat().st_size, time.strftime("%H:%M:%S", time.localtime(con.stat().st_mtime)))
print("HOVER2", hov.stat().st_size, time.strftime("%H:%M:%S", time.localtime(hov.stat().st_mtime)))
