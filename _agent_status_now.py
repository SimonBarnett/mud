import datetime
import os
from pathlib import Path

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("now", now)

for p in (
    Path(r"C:\mud\disc.exe"),
    Path(r"C:\mud\disc.dll"),
    Path(r"C:\mud\host\app\disc.exe"),
    Path(r"C:\mud\host\app\disc.dll"),
    Path(r"C:\mud\disc-agent.log"),
):
    if p.exists():
        st = p.stat()
        m = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S")
        print(f"file {p} {st.st_size} {m}")
    else:
        print(f"MISSING {p}")

import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'disc|grok|python|powershell|bob-ear|agent' } | ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True,
)
print("=== processes ===")
print(r.stdout)
if r.stderr.strip():
    print("STDERR", r.stderr)

# memory
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_OperatingSystem | ForEach-Object { 'freeMB={0} totalMB={1}' -f [int]($_.FreePhysicalMemory/1024), [int]($_.TotalVisibleMemorySize/1024) }"],
    capture_output=True, text=True,
)
print("=== memory ===")
print(r2.stdout)

# console tail
console = Path(r"C:\mud\play-console.txt")
if console.exists():
    data = console.read_bytes()
    print("console bytes", len(data), "mtime", datetime.datetime.fromtimestamp(console.stat().st_mtime).strftime("%H:%M:%S"))
    tail = data[-2500:].decode("utf-8", "replace")
    print("=== console tail ===")
    print(tail)

cmds = Path(r"C:\mud\cmds.txt")
if cmds.exists():
    lines = cmds.read_text(encoding="utf-8", errors="replace").splitlines()
    print("=== cmds tail ===")
    print("\n".join(lines[-8:]))
    print("cmds lines", len(lines), "mtime", datetime.datetime.fromtimestamp(cmds.stat().st_mtime).strftime("%H:%M:%S"))
