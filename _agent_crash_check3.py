import subprocess
import time
from pathlib import Path

def ps(cmd):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True)
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR", r.stderr)

print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))
print("=== disc children and grok ===")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 12424 -or $_.Name -eq 'grok.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok') } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"
)

sessions = Path(r"C:\Users\Administrator\.grok\agent-host\sessions")
print("=== newest sessions ===")
rows = []
for d in sessions.iterdir():
    if d.is_dir():
        rows.append((d.stat().st_mtime, d.name))
rows.sort(reverse=True)
for mtime, name in rows[:12]:
    meta = sessions / name / "meta.json"
    title = ""
    if meta.exists():
        title = meta.read_text(encoding="utf-8")[:180]
    print(round(time.time() - mtime, 1), name, title)
