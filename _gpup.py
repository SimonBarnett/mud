"""Confirm the spectator answers after the GP restart."""
import time
import urllib.request
from pathlib import Path

for _ in range(20):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as resp:
            print("HTTP", resp.status)
            break
    except Exception as exc:
        print("WAIT", type(exc).__name__)
        time.sleep(1)
else:
    raise SystemExit("spectator down")
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
