import subprocess
import time

def snap():
    r = subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
         "Get-Process disc,pythonw,msedgewebview2 -ErrorAction SilentlyContinue | ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.Id, $_.ProcessName, [int]$_.CPU, $_.Responding }"],
        capture_output=True, text=True, errors="replace", creationflags=0x08000000,
    )
    return r.stdout

print("A", time.strftime("%H:%M:%S"))
print(snap())
time.sleep(3)
print("B", time.strftime("%H:%M:%S"))
print(snap())
