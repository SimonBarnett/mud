from pathlib import Path
import datetime
for label, path in (
    ("app", Path(r"C:\mud\host\app\disc.dll")),
    ("live", Path(r"C:\mud\disc.dll")),
):
    data = path.read_bytes()
    st = path.stat()
    print(label, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"),
          "watchdog", "disc-agent.log".encode("utf-16le") in data,
          "startup", "startup resume".encode("utf-16le") in data)
