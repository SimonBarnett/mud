from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 60_000))
    data = f.read().decode("utf-8", "replace")

for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:33:20" or ts > "2026-12-26T18:33:45":
        continue
    msg = str(obj.get("msg") or "")
    if obj.get("pid") in (5640, 14304, 16288) or "daemon" in msg or "usage" in msg:
        print(ts, obj.get("pid"), msg)
