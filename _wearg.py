import hunt_loop as h

for cmd in (
    "remove gloves",
    "put elbow-length black leather gloves in backpack",
    "wear leather gloves",
):
    text = h.send(cmd, timeout=20)
    print("---", cmd, flush=True)
    print(text[-900:], flush=True)
print("DONE", flush=True)
