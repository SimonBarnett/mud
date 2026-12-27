"""Ask the game for saddlebag open, look, and close syntax."""
import hunt_loop as h

for cmd in ("syntax open", "syntax close", "syntax look", "help saddlebags"):
    print("CMD", cmd)
    print(h.plain(h.send(cmd, timeout=20)))
    print("---")
print("DONE", flush=True)
