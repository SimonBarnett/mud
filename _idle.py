import time
from pathlib import Path
print("NOW", time.strftime("%H:%M:%S"))
print("CMDS", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\cmds.txt").stat().st_mtime)))
print("CON", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\play-console.txt").stat().st_mtime)))
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-3:]))
