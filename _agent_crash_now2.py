import json
import subprocess
import time
from pathlib import Path

def ps(cmd):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True)
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR", r.stderr)

print("=== disc children ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 15008 -or $_.Name -eq 'grok.exe' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)
print("=== powershell 15384 children ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 15384 } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)

log = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
print("=== events after 18:01 ===")
with log.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 1_200_000))
    data = f.read().decode("utf-8", "replace")
for line in data.splitlines()[1:]:
    try:
        obj = json.loads(line)
    except Exception:
        continue
    ts = obj.get("ts") or ""
    if ts < "2026-12-26T18:01:00":
        continue
    msg = str(obj.get("msg") or "")
    low = msg.lower()
    sid = obj.get("sid")
    if sid == "06e71c5a-217d-4fcb-954f-89a45c6a4d49" or any(k in low for k in ("quit", "exited", "h2 protocol", "surface channel", "resume", "session.create", "startup complete", "crash", "failed", "pager")):
        if "phase_transition" in msg or "subscription.check" in msg or "per-feature" in msg or "HEAD read" in msg:
            continue
        print(ts, obj.get("lvl"), obj.get("pid"), sid, msg, str(obj.get("ctx"))[:180])

print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))
print("session age", round(time.time() - Path(r"C:\Users\Administrator\.grok\agent-host\sessions\06e71c5a-217d-4fcb-954f-89a45c6a4d49").stat().st_mtime, 1))
