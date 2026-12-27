import hunt_loop as h

listed = h.plain(h.send("list brews for the new", timeout=25))
print(listed[-1500:], flush=True)
low = listed.lower()
if "newbie" not in low:
    print("NO NEWBIE LINE", flush=True)
else:
    bought = h.plain(h.send("buy er", timeout=25))
    print(bought[-800:], flush=True)
print("DONE", flush=True)
