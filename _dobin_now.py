"""Read-only: latest room, cmds, and whether a walker is running."""
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
ps = subprocess.run(
    [
        "powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo|_qfil|_dobin|play_session|spectator|_roommap') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }",
    ],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(ps.stdout.strip() or "(none)")

for name in ("cmds.txt", "play-console.txt", "mapgo.log"):
    p = ROOT / name
    st = p.stat()
    print(f"FILE {name} size={st.st_size} mtime={time.strftime('%H:%M:%S', time.localtime(st.st_mtime))}")

cmds = (ROOT / "cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS_TAIL")
print("\n".join(cmds[-12:]))

raw = (ROOT / "play-console.txt").read_bytes()
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode("utf-8", "replace"))
plain = re.sub(r"39;49m", "", plain)
print("CONSOLE_TAIL")
print(plain[-3500:])
print("NOW", time.strftime("%H:%M:%S"))
