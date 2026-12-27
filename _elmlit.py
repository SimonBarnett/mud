import re
import cmd1

for n in range(15):
    chunk = cmd1.one("east", 40, 2.2)
    low = chunk.lower()
    if "it's dark" not in low and "it is dark" not in low and "obvious exit" in low:
        print("LIT")
        break
    exits = ""
    m = re.findall(r"obvious exits?: ([^\n]+)", chunk, re.I)
    if m:
        exits = m[-1].lower()
    print("EXITS", exits)
    if "east" not in exits:
        print("NOEAST")
        break
else:
    print("CAP")
