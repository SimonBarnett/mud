import subprocess
from pathlib import Path

# Start the deploy outside this agent process tree. Stopping disc.exe kills the
# agent, and a child of the agent would die with it before the new host starts.
cmd = r"C:\Python\Python312\pythonw.exe -u C:\mud\_deploy_disc_agentfix.py"
ps = (
    "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{"
    " CommandLine = '" + cmd.replace("'", "''") + "';"
    " CurrentDirectory = 'C:\\mud'"
    " } | ForEach-Object { 'pid=' + $_.ProcessId + ' rc=' + $_.ReturnValue }"
)
r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, errors="replace")
Path(r"C:\mud\disc-deploy-launch.txt").write_text(
    (r.stdout or "") + "\n" + (r.stderr or "") + "\nexit " + str(r.returncode) + "\n",
    encoding="utf-8",
)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
