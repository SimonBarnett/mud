import subprocess
import time

def snap():
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 15008 -or $_.Name -eq 'grok.exe' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
        capture_output=True, text=True)
    print(r.stdout)

for i in range(8):
    print("===", i, time.strftime("%H:%M:%S"), "===")
    snap()
    time.sleep(4)
