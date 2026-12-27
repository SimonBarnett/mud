"""Stop only the mapgo hunt so the loot alias can be changed."""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

Path(r"C:\mud\mapgo.stop").write_text("stop\n", encoding="utf-8")
print("wrote stop")
deadline = time.time() + 12
while time.time() < deadline:
    check = subprocess.run(
        ["tasklist", "/FI", "PID eq 11092", "/FO", "CSV", "/NH"],
        capture_output=True,
        text=True,
    )
    if "11092" not in check.stdout:
        print("hunt stopped")
        break
    time.sleep(0.4)
else:
    subprocess.run(["taskkill", "/PID", "11092", "/F"], capture_output=True, text=True)
    print("killed 11092")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-400:])
