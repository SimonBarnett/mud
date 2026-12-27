import time
import hunt_loop as h

mark = len(h.console())
h.send("Maintain", timeout=180)
# The alias is a long chain. Wait until Hatchett is back and sharpen has finished.
deadline = time.time() + 240
while time.time() < deadline:
    text = h.plain(h.console()[mark:]).lower()
    if "robert hatchett" in text and ("oilstone" in text or "sharpen" in text or "hone" in text):
        if text.rstrip().endswith(">"):
            break
    time.sleep(1.0)
print(h.plain(h.console()[mark:])[-2500:])
