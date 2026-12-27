import re
import time
from pathlib import Path

cmds_p = Path(r"C:\mud\cmds.txt")
con_p = Path(r"C:\mud\play-console.txt")
print("CMDS_MTIME", time.strftime("%H:%M:%S", time.localtime(cmds_p.stat().st_mtime)))
print("CON_MTIME", time.strftime("%H:%M:%S", time.localtime(con_p.stat().st_mtime)))
cmds = cmds_p.read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS")
print("\n".join(cmds[-6:]))
plain = re.sub(r"\x1b\[[0-9;]*m", "", con_p.read_bytes().decode("utf-8", "replace"))
print("TAIL")
print(plain[-900:])
print("NOW", time.strftime("%H:%M:%S"))
