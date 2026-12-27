from pathlib import Path
import json
p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 250_000))
    data = f.read().decode("utf-8", "replace")
for line in data.splitlines()[1:]:
    if '"pid":15356' not in line:
        continue
    try:
        obj = json.loads(line)
    except Exception:
        continue
    msg = str(obj.get("msg") or "")
    if any(k in msg for k in ("resume", "startup complete", "session.load.done", "live turn", "h2 protocol")):
        print(obj.get("ts"), obj.get("sid"), msg)
