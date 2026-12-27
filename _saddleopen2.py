"""Try open, look, and close using the saddlebag item name."""
import hunt_loop as h

for cmd in (
    "open pair of brown leather saddlebags",
    "look pair of brown leather saddlebags",
    "look in pair of brown leather saddlebags",
    "close pair of brown leather saddlebags",
):
    print("CMD", cmd)
    print(h.plain(h.send(cmd, timeout=20)))
    print("---")
print("DONE", flush=True)
