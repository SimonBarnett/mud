import re
import time
import hunt_loop as h

def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())

for attempt in range(1, 9):
    reply = h.plain(h.send("lead dobin", timeout=20))
    blob = norm(reply)
    print(f"ATTEMPT {attempt} {blob[-180:]}")
    if "none of it" not in blob and "don't feel up" not in blob and "follow" in blob:
        print("FOLLOWING")
        break
    if "don't feel up" in blob:
        time.sleep(10)
    else:
        time.sleep(3)
else:
    print("NOT_FOLLOWING")
print("DONE")
