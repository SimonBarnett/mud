from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== resumes mud session ===")
for line in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in line and "session.resume.started" in line:
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid)
print("=== last h2/surface/stop ===")
for line in text.splitlines():
    if "2026-12-26T18:5" not in line:
        continue
    if any(k in line for k in ("h2 protocol", "surface channel failed", "stopped serving", "session.resume.started", "closing the local")):
        if "per-feature" in line:
            continue
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        msg = ""
        if '"msg":"' in line:
            msg = line.split('"msg":"', 1)[1].split('"', 1)[0]
        print(ts, "pid", pid, msg)
