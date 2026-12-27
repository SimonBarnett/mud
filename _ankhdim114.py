import hunt_loop as h

text = h.plain(h.console()[-60000:])
# Print each movement echo and the exits line that follows.
lines = text.splitlines()
for i, line in enumerate(lines):
    if line.startswith(">> '") and any(d in line for d in ("west", "south", "southwest", "southeast", "northeast", "north")):
        exits = ""
        desc = ""
        for later in lines[i + 1 : i + 18]:
            if later.startswith(">> "):
                break
            if "obvious exit" in later.lower():
                exits = later.strip()
            if not desc and later.strip() and not later.strip().startswith((">", "It is", "There are")):
                desc = later.strip()[:90]
        print(line, "|", desc, "|", exits)
