import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo|_qfil|play_session|spectator|cyclewatch') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
