import json
import time
from pathlib import Path

log = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
print("log size", log.stat().st_size)
with log.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 2_500_000))
    data = f.read().decode("utf-8", "replace")

keys = (
    "h2 protocol",
    "surface channel",
    "session.resume",
    "startup complete",
    "quit",
    "exited",
    "crash",
    "fatal",
    "panic",
    "oom",
    "out of memory",
    "worker",
    "agent-host",
    "background service",
    "disconnect",
    "killed",
    "signal",
)
print("=== timeline ===")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T17:40:00":
        continue
    msg = str(obj.get("msg") or "")
    low = msg.lower()
    ctx = str(obj.get("ctx") or "")
    blob = (low + " " + ctx.lower())
    if any(k in blob for k in keys):
        if any(skip in msg for skip in ("phase_transition", "subscription.check", "per-feature", "HEAD read")):
            continue
        print(ts, obj.get("lvl"), "pid", obj.get("pid"), "sid", obj.get("sid"), msg, ctx[:220])
