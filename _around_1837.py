from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 80_000))
    data = f.read().decode("utf-8", "replace")

print("=== pids 18:36:50 to 18:37:20 ===")
seen = set()
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:36:50" or ts > "2026-12-26T18:37:20":
        continue
    pid = obj.get("pid")
    if pid not in seen:
        seen.add(pid)
        print("pid", pid, "first", ts, obj.get("msg"))
print("pids", sorted(x for x in seen if x is not None))
