import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "$p = Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 15008 -and $_.Name -eq 'powershell.exe' }; $p | ForEach-Object { 'PTY {0} start={1} cmd={2}' -f $_.ProcessId, $_.CreationDate, $_.CommandLine; Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $_.ProcessId } }; foreach ($x in $p) { Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $x.ProcessId } | ForEach-Object { ' child {0} {1} {2}' -f $_.ProcessId, $_.Name, $_.CommandLine } }"],
    capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
