from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
lines = [ln for ln in text.splitlines() if '"pid":5488' in ln]
print("count", len(lines))
for ln in lines[-8:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    err = ln.split('"error":"', 1)[1].split('"', 1)[0][:160] if '"error":"' in ln else ""
    print(ts, msg, err)
print("--- warns ---")
for ln in lines:
    if '"lvl":"warn"' in ln or "h2 protocol" in ln or "closing" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        print(ts, msg)
print("--- resumes ---")
for ln in text.splitlines():
    if "session.resume.started" in ln and "06e71c5a" in ln and "T19:2" in ln:
        print(ln.split('"ts":"',1)[1][:23], "pid", ln.split('"pid":',1)[1].split(",",1)[0])
