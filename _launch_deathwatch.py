import subprocess
from pathlib import Path
cmd = r"C:\Python\Python312\pythonw.exe -u C:\mud\_deathwatch.py"
ps = (
    "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{"
    " CommandLine = '" + cmd + "';"
    " CurrentDirectory = 'C:\\mud'"
    " } | ForEach-Object { 'pid=' + $_.ProcessId + ' rc=' + $_.ReturnValue }"
)
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
Path(r"C:\mud\deathwatch-launch.txt").write_text((r.stdout or "") + (r.stderr or ""), encoding="utf-8")
print(r.stdout)
print("exit", r.returncode)
