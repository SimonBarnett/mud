import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=(Get-Date).AddMinutes(-15)} -ErrorAction SilentlyContinue | Select-Object -First 20 TimeCreated, Id, ProviderName, @{n='Msg';e={ if ($_.Message) { $_.Message.Substring(0,[Math]::Min(200,$_.Message.Length)) } }} | Format-List"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout or "(no app events)")
print("stderr", r.stderr)
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-ChildItem 'C:\\ProgramData\\Microsoft\\Windows\\WER\\ReportArchive','C:\\ProgramData\\Microsoft\\Windows\\WER\\ReportQueue','C:\\Users\\Administrator\\AppData\\Local\\Microsoft\\Windows\\WER' -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt (Get-Date).AddMinutes(-20) -and -not $_.PSIsContainer } | Sort-Object LastWriteTime -Descending | Select-Object -First 15 LastWriteTime, FullName | Format-Table -AutoSize | Out-String -Width 220"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("WER")
print(r2.stdout or "(none)")
