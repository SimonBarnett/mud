import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'look'")
print(plain[max(0, idx-400):idx+500])
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
print("---LOG---")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-200:])
