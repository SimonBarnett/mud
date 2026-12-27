import hunt_loop as h

text = h.plain(h.console())
found = text.rfind(">> 'northeast'", 0, text.rfind("four-way junction of Prouts"))
# Start at the northeast that left the junction during the earlier walk.
start = text.find(">> 'northeast'", text.find("four-way junction of Prouts", 21900000))
print("start", start)
chunk = text[start:start + 80000]
moves = []
for line in chunk.splitlines():
    if line.startswith(">> '"):
        cmd = line[4:].strip().strip("'")
        if cmd in {"north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest"}:
            moves.append(cmd)
        if "predominately given" in line:
            break
    if "predominately given" in line.lower() or "corner of Phedre Road and" in line:
        print("hit", line[:100])
        break
print("moves", len(moves))
print(moves[:80])
