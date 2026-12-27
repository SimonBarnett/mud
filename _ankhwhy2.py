import hunt_loop as h

plain = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
# last few east arrivals after the ladder climb
idx = plain.rfind("You clamber up the ladder.")
chunk = plain[idx:]
parts = chunk.split(">> '")
for part in parts:
    if part.startswith("east'") or part.startswith("up'"):
        print(">> '" + part[:700])
        print("---")
