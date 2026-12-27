from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 400_000))
    data = f.read().decode("utf-8", "replace")

print("=== daemon start/stop and h2 after 18:25 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:25:50":
        continue
    msg = str(obj.get("msg") or "")
    if any(k in msg for k in ("daemon started", "stopped serving", "h2 protocol", "surface channel", "session.resume", "quit", "pager.exited")):
        print(ts, obj.get("pid"), obj.get("sid"), msg)
