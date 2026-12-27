import subprocess
cmd = [
    "powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
    "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -in 1512,1860,5668 } | Select-Object ProcessId,Name,CommandLine | Format-List",
]
r = subprocess.run(cmd, capture_output=True, text=True, creationflags=0x08000000)
print(r.stdout)
print(r.stderr)
