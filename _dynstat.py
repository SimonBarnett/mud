"""Show live writers, console tail, and latest containers look. Sends no MUD command."""
import subprocess
from pathlib import Path

procs = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | Select-Object ProcessId,CreationDate,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(procs)
print("SPEC_MTIME", Path(r"C:\mud\spectator.py").stat().st_mtime)
raw = Path(r"C:\mud\play-console.txt").read_bytes()
tail = raw[-12000:].decode("utf-8", errors="replace")
plain = __import__("re").sub(r"\x1b\[[0-9;]*m", "", tail)
print("---TAIL---")
print(plain[-4000:])
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
idx = text.rfind(">> 'look containers'")
if idx < 0:
    idx = text.rfind(">> 'l containers'")
print("---LOOK---")
print(__import__("re").sub(r"\x1b\[[0-9;]*m", "", text[idx:idx+3500] if idx >= 0 else "none"))
print("---NICKTAIL---")
nidx = text.rfind("Changed nickname containers")
print(__import__("re").sub(r"\x1b\[[0-9;]*m", "", text[nidx:nidx+400] if nidx >= 0 else "none"))
