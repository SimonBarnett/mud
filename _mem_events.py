import ctypes
import subprocess
from ctypes import wintypes

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]
st = MEMORYSTATUSEX()
st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
print(f"mem load {st.dwMemoryLoad}% availMB {st.ullAvailPhys // (1024*1024)} totalMB {st.ullTotalPhys // (1024*1024)}")

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=(Get-Date).AddMinutes(-20)} -ErrorAction SilentlyContinue | Where-Object { $_.Id -in 1000,1001,1002 -or $_.ProviderName -match 'Application Error|Windows Error|.NET' } | Select-Object -First 12 TimeCreated, Id, ProviderName, @{n='Msg';e={$_.Message.Substring(0,[Math]::Min(240,$_.Message.Length))}} | Format-List"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout or "(no events)")
print(r.stderr)
