from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 250_000))
    data = f.read().decode("utf-8", "replace")

rows = []
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    if obj.get("pid") != 16288:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:36:40":
        continue
    rows.append((ts, obj.get("lvl"), obj.get("msg"), str(obj.get("ctx"))[:140]))

print("count", len(rows))
for row in rows[-25:]:
    print(row[0], row[1], row[2], row[3])
