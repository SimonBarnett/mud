import time
import hunt_loop as h

CLOTH = (
    "durable loose-fitting brown linen cloak",
    "sturdy brown rain cloak",
    "durable brown linen medium satchel",
    "large backpack",
)


def wait_sew(mark: int) -> str:
    deadline = time.time() + 90
    while time.time() < deadline:
        text = h.plain(h.console()[mark:])
        low = text.lower()
        if "put the small silver needle and the thread spool" in low and low.rstrip().endswith(">"):
            return text
        if "cannot find" in low and "needle" in low and low.rstrip().endswith(">"):
            return text
        time.sleep(0.4)
    return h.plain(h.console()[mark:])


for attempt in range(1, 12):
    mark = len(h.console())
    h.send("sew", timeout=90)
    text = wait_sew(mark)
    low = text.lower()
    print(f"=== sew {attempt} ===")
    for line in text.splitlines():
        bit = line.strip()
        if any(word in bit.lower() for word in ("mend", "stitch", "sew", "thread", "cannot", "needle", "cloak", "satchel", "backpack")):
            print(bit)
    cloak_done = (
        "brown linen cloak doesn't need to be mended" in low
        or "brown linen cloak looks as good as new" in low
        or "brown linen cloak is as good as new" in low
    )
    failed = "destroying the thread" in low or "cannot find" in low
    if cloak_done and not failed:
        print("CLOTH FIXED")
        break
    if "cannot find" in low and ("thread" in low or "needle" in low):
        print("STOP missing needle or thread")
        break
else:
    print("STOP sew did not finish the cloth")
