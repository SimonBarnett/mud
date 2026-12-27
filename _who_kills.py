import datetime
from pathlib import Path

for name in (
    r"C:\Users\Administrator\.grok\agent-host\daemon-logs\daemon-2436-5d78ec1782fe590d.log",
    r"C:\Users\Administrator\.grok\agent-host\daemon-logs\daemon-11012-b6763fd2750bab7b.log",
    r"C:\Users\Administrator\.grok\agent-host\daemon-logs\daemon-7864-16a07332d8894bb1.log",
):
    p = Path(name)
    st = p.stat()
    print(p.name, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))

text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== exit-like since 19:12 ===")
for ln in text.splitlines():
    if "T19:1" not in ln and "T19:2" not in ln:
        continue
    low = ln.lower()
    if any(k in low for k in ("exit", "quit", "fatal", "panic", "crash", "killed", "shutdown", "stdin")):
        if "phase_transition" in ln or "subscription" in ln:
            continue
        ts = ln.split('"ts":"', 1)[1][:23] if '"ts":"' in ln else ""
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0] if '"pid":' in ln else ""
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ln[:120]
        print(ts, pid, msg)
