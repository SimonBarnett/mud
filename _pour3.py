import hunt_loop as h

print(h.plain(h.send("open large light lilac bottle", timeout=20)), flush=True)
print(h.plain(h.send("pour large light lilac bottle into waterskin", timeout=20)), flush=True)
print("DONE", flush=True)
