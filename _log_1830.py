from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 120_000))
    data = f.read().decode("utf-8", "replace")

print("=== after 18:29:30 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:29:30":
        continue
    msg = str(obj.get("msg") or "")
    if any(k in msg for k in ("daemon started", "stopped serving", "h2 protocol", "surface channel", "session.resume", "pager.exited", "quit.started")):
        print(ts, obj.get("pid"), obj.get("sid"), msg)
