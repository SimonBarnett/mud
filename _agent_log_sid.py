from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 3_000_000))
    data = f.read().decode("utf-8", "replace")
lines = data.splitlines()
if size > 3_000_000:
    lines = lines[1:]

want_sids = {
    "f1b3f3ea-f37c-4cd6-9558-c8dd34bc4443",
    "bb03d3b2-80eb-4d91-afa6-5d509de06932",
    "c6bc048b-8d05-4dd7-8b65-69d9a5fb857b",
    "63e8c11d-8fa7-4e07-ade2-4bf8d881af67",
    "aba5b043-e7e3-41bd-87e0-8ca7f12c8517",
}
want_pids = {15436, 15660, 15468, 11464}

print("=== sid/pid events of interest ===")
for line in lines:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    sid = obj.get("sid")
    pid = obj.get("pid")
    msg = str(obj.get("msg") or "")
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T17:30:00":
        continue
    if sid in want_sids or pid in want_pids or any(k in msg.lower() for k in ("exited", "crash", "h2 protocol", "error", "fail", "died", "disconnect", "resume")):
        if "per-feature flags" in msg or "startup phase" in msg or "startup timing" in msg:
            continue
        ctx = obj.get("ctx")
        print(ts, obj.get("lvl"), pid, sid, msg, str(ctx)[:220] if ctx else "")
