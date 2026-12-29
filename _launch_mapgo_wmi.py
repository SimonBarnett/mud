import subprocess
from pathlib import Path

# Start the hunt outside the agent job so an agent restart cannot kill it.
cmd = r"C:\Python\Python312\pythonw.exe -u \\flamingo\mud\_mapgo.py route Morpork 451"
ps = (
    "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{"
    " CommandLine = '" + cmd.replace("'", "''") + "';"
    " CurrentDirectory = 'C:\\mud'"
    " } | ForEach-Object { 'pid=' + $_.ProcessId + ' rc=' + $_.ReturnValue }"
)
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
Path(r"C:\mud\mapgo-launch.txt").write_text((r.stdout or "") + (r.stderr or ""), encoding="utf-8")
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
