import re
import hunt_loop as h

STOP = (
    "lack of experience",
    "lack of money",
    "not enough",
    "don't have enough",
    "do not have enough",
    "cannot afford",
    "can't afford",
    "insufficient funds",
    "any further",
    "not at a high enough",
)

for n in range(1, 41):
    chunk = h.plain(h.send("advance fighting.defence.parrying", timeout=20))
    low = chunk.lower()
    print(f"TRY {n}", flush=True)
    print(chunk[-500:], flush=True)
    if "you advance" in low:
        continue
    if any(p in low for p in STOP):
        print("STOP", flush=True)
        break
    print("STOP unknown", flush=True)
    break
else:
    print("STOP cap", flush=True)
print("DONE", flush=True)
