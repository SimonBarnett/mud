"""Diagnose a frozen spectator. Sends no MUD commands."""
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'spectator|play_session|disc\\.exe|_roommap') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)

# CPU sample
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-Process python,pythonw,disc -ErrorAction SilentlyContinue | ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.Id, $_.ProcessName, [int]$_.CPU, $_.WorkingSet64 }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("CPU1")
print(r2.stdout)

for name in ("play-console.txt", "cmds.txt", "hover-panels.json"):
    p = Path(r"C:\mud") / name
    if p.exists():
        st = p.stat()
        print(f"FILE {name} size={st.st_size} mtime={time.strftime('%H:%M:%S', time.localtime(st.st_mtime))}")
    else:
        print(f"FILE {name} MISSING")
print("NOW", time.strftime("%H:%M:%S"))

def probe(url, timeout):
    t0 = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read(300)
            print(f"HTTP {url} {resp.status} {time.time()-t0:.2f}s {body[:80]!r}")
    except Exception as exc:
        print(f"HTTP {url} FAIL {time.time()-t0:.2f}s {type(exc).__name__}: {exc}")

probe("http://127.0.0.1:8765/", 8)
probe("http://127.0.0.1:8765/tells", 8)
probe("http://127.0.0.1:8765/plan/state", 8)

# port
s = socket.socket()
s.settimeout(2)
try:
    s.connect(("127.0.0.1", 8765))
    print("PORT 8765 open")
except Exception as exc:
    print("PORT 8765", type(exc).__name__, exc)
finally:
    s.close()
