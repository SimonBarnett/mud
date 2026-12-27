import re
import cmd1

def exits_of(chunk):
    m = re.findall(r"obvious exits?: ([^\n.]+)", chunk, re.I)
    return m[-1].lower().strip() if m else ""

chunk = cmd1.one("southwest", 40, 2.2)
print("EXITS", exits_of(chunk))
for n in range(8):
    chunk = cmd1.one("west", 40, 2.2)
    ex = exits_of(chunk)
    print("EXITS", ex)
    if "west, east and north" in ex or "west, east, and north" in ex:
        print("CAKE")
        break
