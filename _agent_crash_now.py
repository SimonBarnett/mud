import json
import subprocess
import time
from pathlib import Path

def ps(cmd):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True)
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR", r.stderr)

print("now", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))
print("=== processes ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'grok|disc|python|powershell' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)

sessions = Path(r"C:\Users\Administrator\.grok\agent-host\sessions")
print("=== newest sessions ===")
rows = []
for d in sessions.iterdir():
    if d.is_dir():
        rows.append((d.stat().st_mtime, d.name))
rows.sort(reverse=True)
for mtime, name in rows[:8]:
    meta = sessions / name / "meta.json"
    title = meta.read_text(encoding="utf-8")[:220] if meta.exists() else ""
    print(round(time.time() - mtime, 1), name, title)

log = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
print("=== recent crash/resume/quit ===")
with log.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 800_000))
    data = f.read().decode("utf-8", "replace")
lines = data.splitlines()[1:]
for line in lines:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T17:56:00":
        continue
    msg = str(obj.get("msg") or "")
    low = msg.lower()
    if any(k in low for k in ("quit", "exit", "crash", "h2 protocol", "surface channel", "resume", "session.create", "startup complete", "nothing_to_resume", "failed")):
        print(ts, obj.get("lvl"), obj.get("pid"), obj.get("sid"), msg, str(obj.get("ctx"))[:200])
