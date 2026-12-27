import subprocess
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -in 9016,12336,13148,15436,12260,7684,11760,10208,11132,10864,14304,13920,12408,7408,10872 } | ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
)
print(r.stdout)
print("exit", r.returncode)
if r.stderr:
    print(r.stderr)

for label, path in (
    ("live dll", Path(r"C:\mud\disc.dll")),
    ("app dll", Path(r"C:\mud\host\app\disc.dll")),
):
    data = path.read_bytes()
    print(label, path.stat().st_size, "disc-agent.log", b"disc-agent.log" in data, "8 checks", b"agent missing for 8 checks" in data)
