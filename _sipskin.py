import re
import hunt_loop as h

for n in range(8):
    chunk = h.plain(h.send("sip waterskin", timeout=15))
    print(chunk, flush=True)
    low = chunk.lower()
    if "closed" in low:
        print(h.plain(h.send("open waterskin")), flush=True)
        continue
    if "what?" in low or "cannot find" in low or "no match" in low or "empty" in low or "nothing" in low:
        print("STOP sip", flush=True)
        break
    hits = list(re.finditer(r"hp:\s*(\d+)\s*\((\d+)\)", low))
    if hits and int(hits[-1].group(1)) * 2 >= int(hits[-1].group(2)):
        print("HALF", hits[-1].group(0), flush=True)
        break
print("DONE", flush=True)
