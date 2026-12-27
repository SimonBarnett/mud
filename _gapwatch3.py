import time
from pathlib import Path

path = Path(r"C:\mud\play-console.txt")
pos = path.stat().st_size
deadline = time.time() + 70
gaps = []
state = "idle"
t_result = None
buf = ""
while time.time() < deadline and len(gaps) < 4:
    data = path.read_bytes()
    if len(data) > pos:
        buf += data[pos:].decode("utf-8", "replace")
        pos = len(data)
    if state == "idle" and ">> 'consider " in buf:
        state = "consider"
        buf = buf[buf.rfind(">> 'consider "):]
    if state == "consider" and (
        "weaker than you" in buf or "easy target" in buf or "equal with you" in buf or "stronger than you" in buf
    ):
        state = "result"
        t_result = time.time()
    if state == "result" and ">> 'clubiai " in buf:
        gaps.append(round(time.time() - t_result, 2))
        print("gap", gaps[-1], flush=True)
        state = "idle"
        buf = ""
        t_result = None
    time.sleep(0.05)
print("gaps", gaps, flush=True)
