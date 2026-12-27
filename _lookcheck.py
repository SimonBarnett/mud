import re
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
# During the chorus girl fight, check whether a look immediately after a special
# would have been recognized as combat.
marks = [m.start() for m in re.finditer(r"(?m)^>> 'look'", text)]
checked = 0
for at in marks:
    before = text[:at]
    window_start = before.rfind(">> 'clubiai girl'")
    if window_start < 0 or at - window_start > 20000:
        continue
    if ">> 'sh'" in before[window_start:]:
        continue
    fighting = h.still_fighting(before[-30000:])
    tail = before[-180:].replace("\n", " ")
    print("fight look detected as combat:", fighting, "|", tail[-120:])
    checked += 1
print("checked", checked)
after = text.rfind(">> 'look'")
print("latest look currently combat:", h.still_fighting(text[-30000:]))
import py_compile
py_compile.compile(r"C:\mud\hunt_loop.py", doraise=True)
py_compile.compile(r"C:\mud\_qfil.py", doraise=True)
print("compiled")
