import os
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
    if r.stderr:
        print("STDERR", r.stderr)

print("=== processes ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'grok|disc|python|conhost|OpenConsole|WindowsTerminal' } | ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)

print("=== disc-settings ===")
print(Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))

sessions = Path(r"C:\Users\Administrator\.grok\agent-host\sessions")
print("=== session sizes ===")
rows = []
for d in sessions.iterdir():
    if not d.is_dir():
        continue
    db = d / "session.sqlite"
    wal = d / "session.sqlite-wal"
    size = db.stat().st_size if db.exists() else 0
    wal_size = wal.stat().st_size if wal.exists() else 0
    mtime = max(
        db.stat().st_mtime if db.exists() else 0,
        wal.stat().st_mtime if wal.exists() else 0,
        d.stat().st_mtime,
    )
    rows.append((mtime, size, wal_size, d.name))
rows.sort(reverse=True)
for mtime, size, wal_size, name in rows[:20]:
    print(f"{name} db={size} wal={wal_size} age_s={round(time.time()-mtime,1)}")

print("=== bloated ===")
b = sessions / "35700e39-0d8a-4232-8b32-f31b349dc70d" / "session.sqlite"
if b.exists():
    print("bloated", b.stat().st_size, "mtime", b.stat().st_mtime)
else:
    print("bloated missing")

print("=== saved session ===")
s = sessions / "aba5b043-e7e3-41bd-87e0-8ca7f12c8517"
print("exists", s.exists())
if s.exists():
    for p in sorted(s.iterdir()):
        print(p.name, p.stat().st_size, p.stat().st_mtime)

print("=== disc.exe times ===")
for p in [Path(r"C:\mud\disc.exe"), Path(r"C:\mud\disc.dll"), Path(r"C:\mud\host\MainForm.cs")]:
    if p.exists():
        print(p, p.stat().st_size, p.stat().st_mtime)
