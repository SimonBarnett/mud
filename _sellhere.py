import json
from pathlib import Path

import hunt_loop as h
from _circhunt import sell_loot

sell_loot()
if h.loot_blocked():
    raise SystemExit(0)

path = Path(__file__).resolve().parent / "reset-steps.json"
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    data = {}
if isinstance(data, dict) and data.get("sell_mount"):
    import reset

    print("MOUNT after sell", flush=True)
    reset.care_mount()
