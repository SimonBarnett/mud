from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 600_000))
    data = f.read().decode("utf-8", "replace")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:07:30":
        continue
    pid = obj.get("pid")
    msg = str(obj.get("msg") or "")
    if pid in (13772, 8120) or "h2 protocol" in msg or "surface channel" in msg or "quit" in msg.lower() or "exited" in msg.lower() or "crash" in msg.lower():
        if "phase_transition" in msg:
            continue
        print(ts, obj.get("lvl"), pid, obj.get("sid"), msg, str(obj.get("ctx"))[:200])
