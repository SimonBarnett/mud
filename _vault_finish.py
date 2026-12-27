"""Refill the waterskin from the vault tea bottle and drop empty bottles."""
import hunt_loop as h
import reset


def show(cmd: str, timeout: float = 25) -> str:
    reply = h.plain(h.send(cmd, timeout=timeout))
    print("CMD", cmd)
    print(reply[-700:])
    return reply


look = show("look")
if "iron-lined" not in look.lower():
    print("FAULT not in vault")
    raise SystemExit(2)
show("cond cavalry sabre")
reset.refill_waterskin()
reset.drop_empty_bottles()
show("shake waterskin")
show("look in drawer")
show("inv")
print("DONE vault finish")
