from pathlib import Path
import datetime
p = Path(r"C:\mud\host\app\disc.dll")
data = p.read_bytes()
st = p.stat()
print(st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
for s in ("startup resume", "agent miss", "false dead", "disc-agent.log"):
    print(s, s.encode("utf-16le") in data)
