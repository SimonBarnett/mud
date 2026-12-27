import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-Process disc,grok -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, HandleCount, @{n='MB';e={[int]($_.WorkingSet64/1MB)}}, StartTime | Format-Table -AutoSize | Out-String -Width 140"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
print("other grok still up?")
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-Process -Id 15436,5488,15032 -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, StartTime | Format-Table -AutoSize | Out-String"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r2.stdout)
