import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=(Get-Date).AddMinutes(-20)} -ErrorAction SilentlyContinue | Where-Object { $_.ProviderName -match 'Application Error|Windows Error|.NET' -or $_.Message -match 'grok|disc.exe' } | Select-Object -First 12 TimeCreated, Id, ProviderName, LevelDisplayName | Format-Table -AutoSize | Out-String -Width 200",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print(r.stderr)
