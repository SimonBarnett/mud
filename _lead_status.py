import datetime
import subprocess
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'play_session|_mapgo\\.py|_qfil\\.py|_morpork\\.py') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
text = Path(r"C:\mud\play-console.txt").read_bytes()[-12000:].decode("utf-8", "replace")
# strip simple ansi for reading
import re
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
print("--- recent lead ---")
lines = plain.splitlines()
for i, line in enumerate(lines):
    if "lead" in line.lower() or "follow" in line.lower() or "dobin" in line.lower() or "blood bay" in line.lower():
        print(line)
print("--- tail ---")
print("\n".join(lines[-18:]))
print("cmds mtime", datetime.datetime.fromtimestamp(Path(r"C:\mud\cmds.txt").stat().st_mtime).strftime("%H:%M:%S"))
print("console mtime", datetime.datetime.fromtimestamp(Path(r"C:\mud\play-console.txt").stat().st_mtime).strftime("%H:%M:%S"))
