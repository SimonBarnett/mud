"""Restart spectator.py and leave the play session running."""
import subprocess
import time
import urllib.request

subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }",
    ],
    check=False,
    creationflags=0x08000000,
)
time.sleep(1)
subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\spectator.py"],
    cwd=r"C:\mud",
    creationflags=0x00000008 | 0x08000000,
)
ok = False
for _ in range(40):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as resp:
            if resp.status == 200:
                ok = True
                break
    except Exception:
        time.sleep(0.5)
print("SPECTATOR", "up" if ok else "down")
