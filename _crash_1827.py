from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 250_000))
    data = f.read().decode("utf-8", "replace")

print("=== 18:27:10 to 18:28:20 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:27:10" or ts > "2026-12-26T18:28:20":
        continue
    msg = str(obj.get("msg") or "")
    if any(skip in msg for skip in ("load finished", "load started", "startup timing", "AuthManager", "phase_transition", "per-feature")):
        continue
    print(ts, obj.get("lvl"), obj.get("pid"), obj.get("sid"), msg, str(obj.get("ctx"))[:160])
