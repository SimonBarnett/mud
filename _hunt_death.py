import datetime
from pathlib import Path

pid = Path(r"C:\mud\mapgo.pid")
print("pidfile", pid.read_text(encoding="utf-8") if pid.exists() else "missing", datetime.datetime.fromtimestamp(pid.stat().st_mtime).strftime("%H:%M:%S") if pid.exists() else "")

# console slice around last look
raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = raw.decode("utf-8", "replace")
idx = text.rfind(">> 'look'")
print("last look idx", idx, "console chars", len(text))
print(text[idx:idx+1800] if idx >= 0 else "no look")
print("--- after look tail ---")
print(text[-800:])
