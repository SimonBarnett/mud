from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
print("size", p.stat().st_size)
# read last ~2MB
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 2_000_000))
    data = f.read().decode("utf-8", "replace")
lines = data.splitlines()
if size > 2_000_000:
    lines = lines[1:]
print("tail lines", len(lines))

interesting = []
for line in lines:
    low = line.lower()
    if any(k in low for k in ("\"lvl\":\"error\"", "\"lvl\":\"warn\"", "h2 protocol", "crash", "panic", "fatal", "exited", "disconnect", "failed")):
        interesting.append(line)

print("interesting", len(interesting))
for line in interesting[-40:]:
    try:
        obj = json.loads(line)
        print(obj.get("ts"), obj.get("lvl"), obj.get("pid"), obj.get("sid"), obj.get("msg"), str(obj.get("ctx"))[:240])
    except Exception:
        print(line[:300])

print("=== last 15 lines ===")
for line in lines[-15:]:
    try:
        obj = json.loads(line)
        print(obj.get("ts"), obj.get("lvl"), obj.get("pid"), obj.get("sid"), obj.get("msg"))
    except Exception:
        print(line[:200])
