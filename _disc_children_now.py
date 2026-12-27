import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 15008 -or $_.Name -eq 'grok.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok') } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|{4}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
