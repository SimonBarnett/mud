from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 80_000))
    data = f.read().decode("utf-8", "replace")

for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:39:30" or ts > "2026-12-26T18:41:00":
        continue
    msg = str(obj.get("msg") or "")
    if "daemon started" in msg or "stopped serving" in msg or "surface channel" in msg:
        print(ts, obj.get("pid"), msg)
