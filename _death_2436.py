from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
for pid in ("11012", "2436", "15048"):
    lines = [ln for ln in text.splitlines() if f'"pid":{pid}' in ln]
    print("====", pid, "count", len(lines))
    for ln in lines[-8:]:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        err = ln.split('"error":"', 1)[1].split('"', 1)[0][:160] if '"error":"' in ln else ""
        print(ts, msg, err)
    print("-- warns --")
    for ln in lines:
        if '"lvl":"warn"' in ln or '"lvl":"error"' in ln or "h2 protocol" in ln:
            ts = ln.split('"ts":"', 1)[1][:23]
            msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
            print(ts, msg)
