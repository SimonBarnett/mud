"""Check whether command send path is alive. No game commands."""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'play_session|spectator|_roommap|disc.exe|_mapgo' -or $_.Name -eq 'disc.exe' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print("PROCS")
print(ps)

for name in ("cmds.txt", "play-console.txt", "mapgo.log"):
    path = ROOT / name
    if not path.exists():
        print(name, "missing")
        continue
    stat = path.stat()
    print(name, "size", stat.st_size, "mtime", time.strftime("%H:%M:%S", time.localtime(stat.st_mtime)))

cmds = (ROOT / "cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS TAIL")
for line in cmds[-12:]:
    print(repr(line))

raw = (ROOT / "play-console.txt").read_bytes()[-4000:]
text = raw.decode("utf-8", errors="replace")
plain = __import__("re").sub(r"\x1b\[[0-9;]*m", "", text)
print("CONSOLE TAIL")
print(plain[-1800:])

try:
    import urllib.request
    with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=5) as resp:
        print("SPECTATOR", resp.status, resp.getheader("Content-Type"))
except Exception as exc:
    print("SPECTATOR FAIL", type(exc).__name__, exc)
