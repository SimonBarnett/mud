import importlib.util
import re
from pathlib import Path
import hunt_loop as h

spec = importlib.util.spec_from_file_location("qfil", r"C:\mud\_qfil.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

text = q.plain()
# Reproduce the text as it stood at scan 2, ending at the look after map door text
# and before the next map door text.
look = text.rfind(">> 'look'")
maps = [m.start() for m in re.finditer(r"(?m)^>> 'map door text'", text)]
print("last map positions", maps[-3:], "last look", look)
cut = maps[-1]
segment = text[:cut]
at = segment.lower().rfind("obvious exit")
start = segment.rfind(">> ", 0, at)
room = segment[start if start >= 0 else max(0, at - 2500): at + 1500]
print("--- last_room_text at scan 2 ---")
print(room)
print("--- beings ---", h.beings(room))
print("--- after exits ---")
print(h.after_exits(room))
