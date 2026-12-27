"""Read the live containers nickname. Then stop."""
import hunt_loop as h

print(h.plain(h.send("nickname containers", timeout=20)))
print("---")
print(h.plain(h.send("nickname cnt", timeout=20)))
print("DONE", flush=True)
