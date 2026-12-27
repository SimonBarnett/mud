from pathlib import Path
import datetime

text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
lines = [ln for ln in text.splitlines() if '"pid":15048' in ln]
print("15048 count", len(lines))
print("=== last ===")
for ln in lines[-12:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    err = ln.split('"error":"', 1)[1].split('"', 1)[0][:180] if '"error":"' in ln else ""
    print(ts, msg, err)
print("=== warns ===")
for ln in lines:
    if '"lvl":"warn"' in ln or '"lvl":"error"' in ln or "h2 protocol" in ln or "closing" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        err = ln.split('"error":"', 1)[1].split('"', 1)[0][:180] if '"error":"' in ln else ""
        print(ts, msg, err)

print("=== resumes ===")
for ln in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in ln and "session.resume.started" in ln and "T19:2" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, pid)

for name in (
    r"C:\Users\Administrator\.grok\agent-host\daemon-logs\daemon-15048-a7ceb28bbf0204b5.log",
    r"C:\mud\agent-deathwatch.log",
    r"C:\mud\disc-agent.log",
):
    p = Path(name)
    if p.exists():
        print(p.name, "mtime", datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"))
