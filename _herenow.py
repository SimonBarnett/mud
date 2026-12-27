"""Look and print the current room."""
import hunt_loop as h

reply = h.plain(h.send("look", timeout=20))
print(reply[-700:])
