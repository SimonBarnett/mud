"""Retry the vault visit from Nella now that the purse has coins."""
import time
from pathlib import Path

import hunt_loop as h
import reset

CMDS = Path(r"C:\mud\cmds.txt")


def plain_tail(n: int = 4000) -> str:
    return h.plain(h.console())[-n:]


def send_raw(cmd: str, timeout: float = 25) -> str:
    """Send one command and wait for its echo and a prompt. Do not halt on a refused move."""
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
    print(reply[-800:])
    return reply


look = show("look")
low = look.lower()
if "iron-lined" not in low:
    inv = show("inv")
    print("PURSE", " ".join(inv.lower().split())[-220:])
    entered = show("north", timeout=20)
    low = entered.lower()
    if "iron-lined" not in low:
        if "your turn" in low or "costs 30p" in low or "intercepts" in low:
            time.sleep(2)
            entered = show("north", timeout=20)
            low = entered.lower()
    if "iron-lined" not in low:
        look = show("look")
        low = look.lower()
    if "iron-lined" not in low:
        print("FAULT not in vault")
        raise SystemExit(2)

show("look in drawer")
show("inv")
reset.vault_chores()
print("DONE vault")
