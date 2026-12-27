import subprocess
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|_morpork\\.py|_morporkmon\\.py|_qfil\\.py|_cyclewatch\\.py') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print("FOUND")
print(r.stdout or "(none)")
killed = []
for line in (r.stdout or "").splitlines():
    pid = line.split("|", 1)[0].strip()
    if not pid.isdigit():
        continue
    # Do not kill this checker if it matched itself.
    cmd = line.split("|", 1)[1] if "|" in line else ""
    if "_stp_hunt_now" in cmd:
        continue
    subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, text=True, creationflags=0x08000000)
    killed.append(pid)
print("KILLED", killed)
stop = Path(r"C:\mud\mapgo.stop")
stop.write_text("stop\n", encoding="utf-8")
print("wrote mapgo.stop")
