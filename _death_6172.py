from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== 6172 last ===")
lines = [ln for ln in text.splitlines() if '"pid":6172' in ln]
print("count", len(lines))
for ln in lines[-8:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    print(ts, msg)
print("=== resumes after 19:00 ===")
for ln in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in ln and "session.resume.started" in ln and "T19:" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid)
print("=== 6172 shutdown/h2 ===")
for ln in lines:
    if any(k in ln for k in ("h2 protocol", "stopped serving", "closing the local", "surface channel")):
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        print(ts, msg)
