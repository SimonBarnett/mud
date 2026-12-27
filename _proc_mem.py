import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-Process node,grok,disc,python,pythonw,powershell -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 25 Id, ProcessName, @{n='MB';e={[int]($_.WorkingSet64/1MB)}}, StartTime | Format-Table -AutoSize | Out-String -Width 160"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
print("mapgo")
from pathlib import Path
import datetime
p = Path(r"C:\mud\mapgo.log")
print(datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"))
print("\n".join(p.read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
print("cmds", datetime.datetime.fromtimestamp(Path(r"C:\mud\cmds.txt").stat().st_mtime).strftime("%H:%M:%S"))
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
print("agentlog")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
