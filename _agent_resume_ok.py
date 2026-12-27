from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 400_000))
    data = f.read().decode("utf-8", "replace")
lines = data.splitlines()[1:]
for line in lines:
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" not in line and '"pid":8120' not in line:
        continue
    try:
        obj = json.loads(line)
    except Exception:
        continue
    msg = str(obj.get("msg") or "")
    if any(k in msg for k in ("resume", "session.", "startup complete", "live turn", "quit", "h2")):
        print(obj.get("ts"), obj.get("pid"), obj.get("sid"), msg, str(obj.get("ctx"))[:180])
