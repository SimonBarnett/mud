import importlib.util
spec = importlib.util.spec_from_file_location("cmd", r"D:\mud\_cmd.py")
# call send by running the file's logic inline
import re, sys, time
from pathlib import Path
OUT = Path(r"D:\mud\play-console.txt")
CMDS = Path(r"D:\mud\cmds.txt")

def send(cmd):
    before = OUT.read_text(encoding="utf-8", errors="replace")
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    token = f">> {cmd!r}"
    deadline = time.time() + 20
    while time.time() < deadline:
        text = OUT.read_text(encoding="utf-8", errors="replace")
        fresh = text[len(before):] if text.startswith(before) else text[-1500:]
        if token in fresh and fresh.rstrip().endswith(">"):
            time.sleep(0.3)
            text = OUT.read_text(encoding="utf-8", errors="replace")
            fresh = text[len(before):] if text.startswith(before) else text[-1500:]
            at = fresh.rfind(token)
            print(fresh[at:], flush=True)
            return
        time.sleep(0.2)
    print("WAIT", cmd, flush=True)
    raise SystemExit(1)

for cmd in [
    "put cutlass in backpack",
    "put brass ring in backpack",
    "put breeches in backpack",
    "put plain white shirt in backpack",
    "put hard leather boots in backpack",
    "bury corpse",
]:
    send(cmd)
