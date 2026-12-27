from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 100_000))
    data = f.read().decode("utf-8", "replace")

print("=== 15900 last lines and nearby daemon ===")
last = []
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:43:30" or ts > "2026-12-26T18:44:55":
        continue
    msg = str(obj.get("msg") or "")
    if obj.get("pid") == 15900 or "daemon" in msg or "surface" in msg or "h2" in msg or "resume" in msg:
        if "phase_transition" in msg or "AuthManager" in msg:
            continue
        last.append(f"{ts} {obj.get('pid')} {msg[:100]}")
for row in last[-30:]:
    print(row)
