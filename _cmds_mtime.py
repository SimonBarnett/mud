import datetime
from pathlib import Path
for name in ("cmds.txt", "play-console.txt"):
    p = Path(r"C:\mud") / name
    print(name, datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"), p.stat().st_size)
