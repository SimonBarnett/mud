"""Look for tea bottles and sabre condition while still in the vault."""
import hunt_loop as h


def show(cmd: str, timeout: float = 25) -> str:
    reply = h.plain(h.send(cmd, timeout=timeout))
    print("CMD", cmd)
    print(reply[-900:])
    return reply


look = show("look")
if "iron-lined" not in look.lower():
    print("FAULT not in vault")
    raise SystemExit(2)
show("open backpack")
show("look in backpack")
show("open satchel")
show("look satchel")
show("open pouch")
show("look pouch")
show("cond sabre in scabbard")
show("look in drawer")
show("shake waterskin")
print("DONE tea search")
