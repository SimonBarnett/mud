import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "$ErrorActionPreference='Continue'; Get-Process grok -ErrorAction SilentlyContinue | ForEach-Object { $id=$_.Id; try { $p=Get-CimInstance Win32_Process -Filter \"ProcessId=$id\"; '{0}|parent={1}|cmd={2}' -f $id, $p.ParentProcessId, $p.CommandLine } catch { '{0}|ERR|{1}' -f $id, $_ } }"],
    capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
