from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 700_000))
    data = f.read().decode("utf-8", "replace")

print("=== pid 10164 and h2 after 18:18 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:18:50":
        continue
    pid = obj.get("pid")
    msg = str(obj.get("msg") or "")
    if pid in (10164, 15356, 15404) or "h2 protocol" in msg or "surface channel" in msg or "quit" in msg.lower() or "exited" in msg.lower() or "daemon started" in msg or "stopped serving" in msg:
        if "phase_transition" in msg or "load finished" in msg or "load started" in msg:
            continue
        print(ts, obj.get("lvl"), pid, obj.get("sid"), msg, str(obj.get("ctx"))[:180])
