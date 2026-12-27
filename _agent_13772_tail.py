from pathlib import Path
import json
p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
rows = []
with p.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if '"pid":13772' in line:
            rows.append(line)
print("count", len(rows))
for line in rows[-6:]:
    obj = json.loads(line)
    print(obj.get("ts"), obj.get("lvl"), obj.get("msg"))
    print(str(obj.get("ctx"))[:300])
