"""Add saddlebags to the containers nicknames and see what look containers shows."""
import hunt_loop as h

names = "backpack&satchel&pouch&waterskin&scabbards&saddlebags"
print(h.plain(h.send("nickname " + names + " as containers", timeout=20)))
print("---")
print(h.plain(h.send("nickname " + names + " as cnt", timeout=20)))
print("---LOOK---")
print(h.plain(h.send("look containers", timeout=30)))
print("DONE", flush=True)
