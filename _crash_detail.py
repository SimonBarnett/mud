from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 160_000))
    data = f.read().decode("utf-8", "replace")

print("=== 18:40:30-18:41:05 and 18:44:20-18:45:05 ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if not (
        ("2026-12-26T18:40:30" <= ts <= "2026-12-26T18:41:05")
        or ("2026-12-26T18:44:20" <= ts <= "2026-12-26T18:45:05")
    ):
        continue
    msg = str(obj.get("msg") or "")
    if any(skip in msg for skip in ("phase_transition", "AuthManager", "startup timing", "load finished", "load started")):
        continue
    if any(k in msg for k in ("h2", "surface", "resume", "daemon", "stopped", "quit", "exited", "turn settled", "turn started", "prompt")):
        print(ts, obj.get("pid"), msg[:80])
