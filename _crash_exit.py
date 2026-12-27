from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 200_000))
    data = f.read().decode("utf-8", "replace")

print("=== quit/exit/crash for 15404 and nearby ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:27:40" or ts > "2026-12-26T18:27:50":
        continue
    print(ts, obj.get("lvl"), obj.get("pid"), obj.get("msg"), str(obj.get("ctx"))[:200])
