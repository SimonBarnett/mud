from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== 7864 around failure ===")
for ln in text.splitlines():
    if '"pid":7864' not in ln:
        continue
    if "T19:12:3" in ln or "T19:12:2" in ln or "T19:12:4" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        err = ""
        if '"error":"' in ln:
            err = ln.split('"error":"', 1)[1].split('"', 1)[0][:180]
        print(ts, msg, err)
print("=== usage polls after 19:00 ===")
for ln in text.splitlines():
    if "T19:" in ln and "usage --json" in ln:
        print(ln[:200])
print("usage count", sum(1 for ln in text.splitlines() if "T19:" in ln and "usage" in ln and "grok" in ln))
