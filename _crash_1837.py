from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 180_000))
    data = f.read().decode("utf-8", "replace")

print("=== 16288 end and 18:36-18:38 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:36:00":
        continue
    pid = obj.get("pid")
    msg = str(obj.get("msg") or "")
    if pid in (16288, 13952) or any(k in msg for k in ("h2 protocol", "surface channel", "session.resume", "pager.exited", "quit", "daemon started", "stopped serving", "crash")):
        if "phase_transition" in msg or "AuthManager" in msg or "startup timing" in msg:
            continue
        print(ts, obj.get("lvl"), pid, obj.get("sid"), msg, str(obj.get("ctx"))[:160])
