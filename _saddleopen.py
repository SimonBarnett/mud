"""Try saddlebag open, look, and close on dobin."""
import hunt_loop as h

for cmd in (
    "help mount carrying",
    "open saddlebags",
    "open dobin saddlebags",
    "look in saddlebags",
    "check dobin saddlebags",
    "close saddlebags",
    "close dobin saddlebags",
):
    print("CMD", cmd)
    print(h.plain(h.send(cmd, timeout=20)))
    print("---")
print("DONE", flush=True)
