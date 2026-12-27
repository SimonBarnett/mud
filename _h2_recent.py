from pathlib import Path
import json
p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 900_000))
    data = f.read().decode("utf-8", "replace")
for line in data.splitlines()[1:]:
    if "h2 protocol" not in line and "surface channel failed" not in line:
        continue
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts >= "2026-12-26T17:50:00":
        print(ts, obj.get("pid"), obj.get("sid"), obj.get("msg"), str(obj.get("ctx"))[:180])
