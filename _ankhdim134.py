import hunt_loop as h

text = h.plain(h.console())
needle = "four-way junction of Prouts"
at = 0
spots = []
while True:
    found = text.find(needle, at)
    if found < 0:
        break
    spots.append(found)
    at = found + 10
print("count", len(spots))
for found in spots[-4:]:
    chunk = text[found:found + 900]
    print("----", found)
    for line in chunk.splitlines():
        if line.startswith(">> '") or "obvious exit" in line.lower() or line.startswith("There are"):
            print(line[:140])
