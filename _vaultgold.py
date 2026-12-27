"""Show recent vault gold handling and current room. Sends no MUD command."""
import re
import subprocess
from pathlib import Path

procs = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(procs)
plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
for needle in (">> 'get gtg", ">> 'put gtg", ">> 'nickname gtg", ">> 'nickname gold"):
    at = plain.rfind(needle)
    print("===", needle, at)
    if at >= 0:
        print(plain[at:at + 400])
        print()
print("---TAIL---")
print(plain[-1200:])
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
