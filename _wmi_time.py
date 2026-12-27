import subprocess
import time
t0 = time.time()
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name = 'python.exe' OR Name = 'pythonw.exe'\" | Measure-Object | Select-Object -ExpandProperty Count"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("wmi python count", (r.stdout or "").strip(), "sec", round(time.time() - t0, 2))
