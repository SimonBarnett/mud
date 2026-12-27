import json
import subprocess
import time
from pathlib import Path

def ps(cmd):
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", cmd],
        capture_output=True,
        text=True,
    )
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR", r.stderr)

print("=== grok and parents ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'grok|powershell|pwsh|disc' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)

print("=== disc children ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 12424 } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"
)

print("=== settings ===")
print(Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))

sessions = Path(r"C:\Users\Administrator\.grok\agent-host\sessions")
for sid in [
    "63e8c11d-8fa7-4e07-ade2-4bf8d881af67",
    "f1b3f3ea-f37c-4cd6-9558-c8dd34bc4443",
    "aba5b043-e7e3-41bd-87e0-8ca7f12c8517",
    "bb03d3b2-80eb-4d91-afa6-5d509de06932",
]:
    d = sessions / sid
    print("===", sid, "exists", d.exists())
    if d.exists():
        meta = d / "meta.json"
        if meta.exists():
            print(meta.read_text(encoding="utf-8")[:500])
        db = d / "session.sqlite"
        if db.exists():
            print("db", db.stat().st_size, "age", round(time.time() - db.stat().st_mtime, 1))

print("=== recent session metas ===")
rows = []
for d in sessions.iterdir():
    meta = d / "meta.json"
    if meta.exists():
        rows.append((meta.stat().st_mtime, d.name, meta.read_text(encoding="utf-8")))
rows.sort(reverse=True)
for mtime, name, text in rows[:8]:
    print(name, "age", round(time.time() - mtime, 1))
    print(text[:400])
    print("---")
