from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
last = []
with p.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if '"pid":15660' in line:
            last.append(line)
print("count", len(last))
for line in last[-8:]:
    try:
        obj = json.loads(line)
        print(obj.get("ts"), obj.get("lvl"), obj.get("sid"), obj.get("msg"), str(obj.get("ctx"))[:220])
    except Exception:
        print(line[:240])
