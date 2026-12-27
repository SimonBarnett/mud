from pathlib import Path
import json

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
with p.open("rb") as f:
    f.seek(0, 2)
    size = f.tell()
    f.seek(max(0, size - 1_500_000))
    data = f.read().decode("utf-8", "replace")
lines = data.splitlines()[1:]

for pid in (15660, 11464, 5440, 15468):
    print("==== pid", pid, "====")
    hits = []
    for line in lines:
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("pid") != pid:
            continue
        msg = str(obj.get("msg") or "")
        if any(k in msg.lower() for k in ("quit", "exit", "crash", "fail", "h2", "died", "disconnect", "surface", "error", "resume")):
            hits.append(obj)
    print("hits", len(hits))
    for obj in hits[-12:]:
        print(obj.get("ts"), obj.get("lvl"), obj.get("sid"), obj.get("msg"), str(obj.get("ctx"))[:200])
