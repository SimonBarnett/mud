"""Enter the vault from Turnwise Broadway and store the Agatean coins."""
import hunt_loop as h
import reset

def go(cmd: str) -> str:
    reply = h.plain(h.send(cmd, timeout=25))
    print(cmd)
    print(reply[-280:])
    return reply

go("northeast")
go("look")
go("down")
go("north")
for cmd in (
    "put 2 agatean empire quarter-rhinus in drawer",
    "put 2 quarter-rhinus in drawer",
    "put 56 agatean empire saveloy-rhinus in drawer",
    "put 56 saveloy-rhinus in drawer",
):
    reply = go(cmd)
    if "you put" in reply.lower():
        print("PUTOK", cmd)
print("---INV---")
print(h.plain(h.send("inv", timeout=25))[-300:])
print("---DRAWER---")
print(h.plain(h.send("look in drawer", timeout=25))[-500:])
reset.to_hatchett()
print("DONE forex")
