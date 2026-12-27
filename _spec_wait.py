"""Wait until spectator answers. No game commands."""
from __future__ import annotations

import time
import urllib.request

deadline = time.time() + 60
last = ""
while time.time() < deadline:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=5) as resp:
            body = resp.read(200)
            print("SPECTATOR", resp.status, len(body))
            break
    except Exception as exc:
        last = f"{type(exc).__name__}: {exc}"
        time.sleep(2)
else:
    print("SPECTATOR FAIL", last)
