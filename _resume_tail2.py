from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== resumes ===")
for line in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in line and "session.resume.started" in line:
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid)
print("=== 18:54 onward notable ===")
for line in text.splitlines():
    if not any(t in line for t in ("T18:54", "T18:55", "T18:56", "T18:57", "T18:58", "T18:59")):
        continue
    if any(k in line for k in ("h2 protocol", "surface channel failed", "stopped serving", "session.resume.started", "closing the local")):
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        msg = line.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in line else ""
        print(ts, "pid", pid, msg)
