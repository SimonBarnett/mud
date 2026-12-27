from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
lines = [ln for ln in text.splitlines() if '"pid":10104' in ln]
print("lines", len(lines))
for ln in lines[-12:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ln[:120]
    print(ts, msg)
print("--- 5172 first ---")
for ln in text.splitlines():
    if '"pid":5172' in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        print(ts, msg)
        break
