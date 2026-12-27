import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
import json

AGENT = "16288"

def snap():
    r = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or $_.Name -eq 'bob-ear.exe' -or $_.Name -eq 'play_session.py' -or ($_.Name -eq 'python.exe' -and $_.CommandLine -match 'play_session') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }",
        ],
        capture_output=True,
        text=True,
    )
    return r.stdout

def crashes():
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
        if ts >= "2026-12-26T18:33:20":
            hits.append(f"{ts} {obj.get('pid')} {obj.get('msg')}")
    return hits

deadline = time.time() + 120
print("watch start", datetime.now(timezone.utc).isoformat(), flush=True)
while time.time() < deadline:
    text = snap()
    usage = "usage --json" in text
    agent = AGENT in text and "grok.exe" in text
    print(
        datetime.now(timezone.utc).strftime("%H:%M:%S"),
        "agent",
        "up" if agent else "MISSING",
        "usage",
        "YES" if usage else "no",
        flush=True,
    )
    if not agent:
        print(text, flush=True)
        break
    time.sleep(10)

print("--- crashes ---", flush=True)
for h in crashes():
    print(h, flush=True)
print("watch end", flush=True)
