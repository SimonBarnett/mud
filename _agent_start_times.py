import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -in 15008,5536,13772,8120,15436 -or $_.ParentProcessId -eq 5536 -or $_.Name -eq 'grok.exe' } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|{4}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
