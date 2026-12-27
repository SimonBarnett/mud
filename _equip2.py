import hunt_loop as h

for cmd in (
    "get greaves",
    "get gloves",
    "get waterskin",
    "wear greaves",
    "wear gloves",
    "wear waterskin",
    "inv",
):
    print("CMD", cmd, flush=True)
    print(h.plain(h.send(cmd, timeout=20))[-700:], flush=True)
print("DONE", flush=True)
