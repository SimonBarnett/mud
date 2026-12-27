import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
import json

def procs():
    r = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or $_.Name -eq 'node.exe' -and $_.CommandLine -match 'xai-grok-agent-host' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }",
        ],
        capture_output=True,
        text=True,
    )
    return [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]

def recent_h2():
    p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
    with p.open("rb") as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - 80_000))
        data = f.read().decode("utf-8", "replace")
    hits = []
    for line in data.splitlines()[1:]:
        if "h2 protocol" not in line and "session.resume.started" not in line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        ts = obj.get("ts") or ""
        if ts >= "2026-12-26T18:28:30":
            hits.append(f"{ts} {obj.get('pid')} {obj.get('msg')}")
    return hits

seen = set()
deadline = time.time() + 80
print("watch", datetime.now(timezone.utc).isoformat(), flush=True)
while time.time() < deadline:
    now = set(procs())
    for ln in sorted(now - seen):
        if "usage --json" in ln or "grok.exe" in ln:
            print(datetime.now(timezone.utc).strftime("%H:%M:%S"), "START", ln[:220], flush=True)
    for ln in sorted(seen - now):
        if "usage --json" in ln or "grok.exe" in ln or "agent-host" in ln:
            print(datetime.now(timezone.utc).strftime("%H:%M:%S"), "STOP", ln[:220], flush=True)
    seen = now
    time.sleep(2)
print("--- h2 ---", flush=True)
for h in recent_h2():
    print(h, flush=True)
print("watch end", flush=True)
