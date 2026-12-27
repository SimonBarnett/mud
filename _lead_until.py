import time
import hunt_loop as h

def followed(text: str) -> bool:
    low = text.lower()
    return "follow" in low and "none of it" not in low and "don't feel up" not in low

for attempt in range(1, 13):
    reply = h.plain(h.send("lead dobin", timeout=20))
    print(f"ATTEMPT {attempt}")
    print(reply)
    if followed(reply):
        print("FOLLOWING")
        break
    if "don't feel up" in reply.lower() or "do not feel up" in reply.lower():
        print("WAIT_GP")
        time.sleep(8)
    else:
        time.sleep(2)
else:
    print("NOT_FOLLOWING")
print("DONE")
