import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=(Get-Date).AddMinutes(-25)} -ErrorAction SilentlyContinue | Where-Object { $_.ProviderName -match 'Resource|Kernel|BugCheck|Application Popup' -or $_.Id -in 2004,2019,1001 } | Select-Object -First 15 TimeCreated, Id, ProviderName, @{n='Msg';e={$_.Message.Substring(0,[Math]::Min(220,$_.Message.Length))}} | Format-List"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("SYSTEM")
print(r.stdout or "(none)")
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-ChildItem 'C:\\ProgramData\\Microsoft\\Windows\\WER\\ReportArchive','C:\\ProgramData\\Microsoft\\Windows\\WER\\ReportQueue' -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt (Get-Date).AddMinutes(-30) } | Sort-Object LastWriteTime -Descending | Select-Object -First 12 LastWriteTime, Name | Format-Table -AutoSize | Out-String -Width 200"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("WER")
print(r2.stdout or "(none)")
