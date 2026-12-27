import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 180
last = ""
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if text != last:
        print(text)
        last = text
    low = text.lower()
    if "done speedwalk" in low or "fault" in low or "halt" in low:
        break
    # process gone?
    pid = Path(r"C:\mud\mapgo.pid")
    if not pid.exists() and text:
        print("PID_GONE")
        break
    time.sleep(2)
else:
    print("TIMEOUT")
print("--- console tail ---")
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-1200:].decode("utf-8", "replace")
print(raw)
