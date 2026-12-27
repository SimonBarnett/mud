"""Read-only status for finding dobin. Sends no MUD commands."""
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
out = []

def add(s=""):
    out.append(s)

# processes via PowerShell, hidden, no $ in this file's shell invocation
ps = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc|grok' } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
    creationflags=0x08000000,
)
add("PROCS")
add(ps.stdout.strip() or "(none)")
if ps.stderr.strip():
    add("PROC_ERR " + ps.stderr.strip()[:500])

for name in ("mapgo.pid", "mapgo.stop", "mapgo.log", "cmds.txt", "play-console.txt"):
    p = ROOT / name
    if p.exists():
        st = p.stat()
        add(f"FILE {name} size={st.st_size} mtime={time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime))}")
    else:
        add(f"FILE {name} MISSING")

cmds = (ROOT / "cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
add("CMDS_TAIL")
add("\n".join(cmds[-25:]))

raw = (ROOT / "play-console.txt").read_bytes()
# shared read already succeeded
text = raw.decode("utf-8", errors="replace")
import re
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
plain = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", plain)
tail = plain[-12000:]
add("CONSOLE_TAIL")
add(tail)

# recent horse mentions
low = plain.lower()
for needle in ("blood bay", "dobin", "forgotten about", "cannot find \"blood bay"):
    idx = low.rfind(needle)
    add(f"LAST {needle!r} idx={idx}")
    if idx >= 0:
        add(plain[max(0, idx - 180): idx + 220].replace("\r", ""))

Path(r"C:\mud\_dobin_status.txt").write_text("\n".join(out), encoding="utf-8")
print("WROTE", len(out), "lines", flush=True)
