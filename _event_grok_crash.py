import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=(Get-Date).AddHours(-2)} -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'grok|disc.exe|powershell' -and $_.LevelDisplayName -match 'Error|Warning' } | Select-Object -First 20 TimeCreated, Id, ProviderName, LevelDisplayName, Message | Format-List"],
    capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
