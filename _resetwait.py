import time
import hunt_loop as h
import hatchett_train

deadline = time.time() + 240
last = ""
while time.time() < deadline:
    text = h.plain(h.console()[-12000:])
    low = text.lower()
    queued = "queued command" in low[-800:]
    at = hatchett_train.at_hatchett()
    line = f"queued={queued} hatchett={at}"
    if line != last:
        print(line, flush=True)
        last = line
    if at and not queued:
        time.sleep(3)
        text = h.plain(h.console()[-12000:])
        if hatchett_train.at_hatchett() and "queued command" not in text.lower()[-800:]:
            print("BACK", flush=True)
            raise SystemExit(0)
    time.sleep(2)
print("STILL OUT", flush=True)
raise SystemExit(2)
