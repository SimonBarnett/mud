import time
from pathlib import Path

path = Path(r"C:\mud\play-console.txt")
pos = path.stat().st_size
deadline = time.time() + 90
state = "idle"
marks = {}
buf = ""
count = 0
while time.time() < deadline and count < 5:
    data = path.read_bytes()
    if len(data) > pos:
        buf += data[pos:].decode("utf-8", "replace")
        pos = len(data)
    now = time.time()
    if state == "idle" and ">> 'consider " in buf:
        marks = {"consider": now}
        state = "consider"
    elif state == "consider" and ("weaker than you" in buf or "easy target" in buf or "equal" in buf or "stronger" in buf):
        marks["result"] = now
        state = "result"
    elif state == "result" and ">> 'clubiai " in buf:
        marks["clubiai"] = now
        print(
            "result_to_clubiai",
            round(marks["clubiai"] - marks["result"], 2),
            "consider_to_result",
            round(marks["result"] - marks["consider"], 2),
            flush=True,
        )
        count += 1
        state = "idle"
        buf = ""
    time.sleep(0.05)
print("done", count, flush=True)
