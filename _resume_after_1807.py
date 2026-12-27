from pathlib import Path
import json
p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 500_000))
    data = f.read().decode("utf-8", "replace")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:07:40":
        continue
    msg = str(obj.get("msg") or "")
    if obj.get("sid") == "06e71c5a-217d-4fcb-954f-89a45c6a4d49" or "resume" in msg or "session.create" in msg or "startup complete" in msg or "pager started" in msg or "AuthManager::new" == msg:
        if "phase_transition" in msg or "subscription" in msg:
            continue
        print(ts, obj.get("pid"), obj.get("sid"), msg)
