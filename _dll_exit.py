from pathlib import Path
import datetime
p = Path(r"C:\mud\host\app\disc.dll")
data = p.read_bytes()
print(datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"), "exit=", "exit=".encode("utf-16le") in data)
