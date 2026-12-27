import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -in 9016,12336,13148,14292,6172,3332 -or ($_.CommandLine -and $_.CommandLine -match '_deploy_disc_agentfix|_mapgo') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print(r.stdout)
print("deploy gone check done")
