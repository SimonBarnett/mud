import time
from pathlib import Path

path = Path(r"C:\mud\play-console.txt")
start = path.stat().st_size
deadline = time.time() + 45
seen_consider = None
consider_at = None
while time.time() < deadline:
    data = path.read_bytes()
    if len(data) < start:
        start = 0
    chunk = data[start:].decode("utf-8", "replace")
    if seen_consider is None and ">> 'consider " in chunk:
        seen_consider = time.time()
        print("consider queued", flush=True)
    if seen_consider and consider_at is None and (
        "weaker than you" in chunk or "easy target" in chunk or "equal with you" in chunk
    ):
        consider_at = time.time()
        print("consider result", round(consider_at - seen_consider, 2), flush=True)
    if consider_at and ">> 'clubiai " in chunk:
        print("clubiai", round(time.time() - consider_at, 2), flush=True)
        break
    time.sleep(0.05)
else:
    print("no gap seen", flush=True)
