import time
import hunt_loop as h

mark = len(h.console())
h.send("sew", timeout=90)
deadline = time.time() + 60
while time.time() < deadline:
    text = h.plain(h.console()[mark:]).lower()
    if "put the small silver needle" in text or "in a pocket in a durable simple brown leather shoulder pouch" in text:
        if text.rstrip().endswith(">"):
            break
    time.sleep(0.5)
print(h.plain(h.console()[mark:])[-2200:])
