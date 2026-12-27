import re
from pathlib import Path

t = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
t = re.sub(r"\x1b\[[0-9;]*m", "", t)
ms = list(re.finditer(r"You are (?:unburdened|burdened|heavily burdened) \((\d+)%\)", t))
print("latest burden", ms[-1].group(0) if ms else None)
cmds = [m.group(1) for m in re.finditer(r"(?m)^>> '([^']*)'", t)]
print("last commands", cmds[-15:])
print("--- tail ---")
print("\n".join(t.splitlines()[-18:]))
print("--- coins ---")
for m in list(re.finditer(r"(?im)^.*(?:put coins|coins in (?:a pocket in )?the large backpack|you receive).*$", t))[-8:]:
    print(m.group(0)[:200])
