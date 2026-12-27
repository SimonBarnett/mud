from pathlib import Path
import datetime
p = Path(r"C:\Users\Administrator\.grok\agent-host\sessions\06e71c5a-217d-4fcb-954f-89a45c6a4d49\session.sqlite")
st = p.stat()
print("sqlite", st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== 6172 last ===")
lines = [ln for ln in text.splitlines() if '"pid":6172' in ln]
for ln in lines[-4:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    err = ln.split('"error":"', 1)[1].split('"', 1)[0][:160] if '"error":"' in ln else ""
    print(ts, msg, err)
print("=== 15344 last ===")
lines = [ln for ln in text.splitlines() if '"pid":15344' in ln]
for ln in lines[-4:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    err = ln.split('"error":"', 1)[1].split('"', 1)[0][:160] if '"error":"' in ln else ""
    print(ts, msg, err)
