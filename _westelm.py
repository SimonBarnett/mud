import re
import cmd1

def exits_of(chunk):
    m = re.findall(r"obvious exits?: ([^\n.]+)", chunk, re.I)
    if not m:
        return ""
    return re.sub(r"\s+", " ", m[-1]).strip().lower()

for n in range(16):
    chunk = cmd1.one("west", 40, 2.0)
    ex = exits_of(chunk)
    print("EXITS", ex)
    parts = [p.strip() for p in ex.replace(" and ", ",").split(",") if p.strip()]
    if len(parts) >= 5 or "northeast" in parts:
        print("STOP")
        break
    if "west" not in parts:
        print("NOWEST")
        break
    if "it's dark" not in chunk.lower() and "it is dark" not in chunk.lower():
        print("LIT")
        print(chunk[-500:])
        break
