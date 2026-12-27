"""Shake vault lamp-oil bottles and saddlebags for empties. Do not pour oil."""
import hunt_loop as h


def show(cmd: str, timeout: float = 25) -> str:
    reply = h.plain(h.send(cmd, timeout=timeout))
    print("CMD", cmd)
    print(reply[-500:])
    return reply


look = show("look")
if "iron-lined" not in look.lower():
    print("FAULT not in vault")
    raise SystemExit(2)
show("mnt")
for _ in range(3):
    got = show("get medium sized mustard yellow bottle from drawer")
    if "you get" not in got.lower():
        break
    show("open medium sized mustard yellow bottle")
    shaken = show("shake medium sized mustard yellow bottle")
    if "empty" in shaken.lower():
        show("drop medium sized mustard yellow bottle")
    else:
        show("close medium sized mustard yellow bottle")
        show("put medium sized mustard yellow bottle in drawer")
show("look in drawer")
print("DONE empty check")
