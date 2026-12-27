"""Enter Nella's vault and test put money except lcur. Does not halt on a refused move."""
import time
from pathlib import Path

import hunt_loop as h

CMDS = Path(r"C:\mud\cmds.txt")


def send_raw(cmd: str, timeout: float = 25) -> str:
    mark = len(h.console())
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    token = f">> {cmd!r}"
    deadline = time.time() + timeout
    while time.time() < deadline:
        chunk = h.console()[mark:]
        if token in chunk and ">" in h.plain(chunk.split(token, 1)[1]):
            time.sleep(0.4)
            return h.plain(h.console()[mark:])
        time.sleep(0.2)
    return h.plain(h.console()[mark:])


def show(cmd: str, timeout: float = 25) -> str:
    reply = send_raw(cmd, timeout=timeout)
    print("CMD", cmd)
    print(reply[-1000:])
    print("---")
    return reply


look = show("look")
if "iron-lined" not in look.lower():
    entered = show("north", timeout=20)
    low = entered.lower()
    if "iron-lined" not in low:
        if "your turn" in low or "costs 30p" in low or "intercepts" in low or "pay nella" in low:
            time.sleep(2)
            entered = show("north", timeout=20)
        if "iron-lined" not in entered.lower() and "iron-lined" not in show("look").lower():
            print("FAULT not in vault")
            raise SystemExit(2)

show("inv")
show("put money except lcur in vault")
show("inv")
show("look in drawer")
left = show("south")
if "iron-lined" in left.lower():
    print("FAULT still in vault")
    raise SystemExit(2)
print("DONE vault lcur")
