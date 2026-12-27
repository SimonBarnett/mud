import datetime
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
for name in ("mapgo.log", "cmds.txt", "play-console.txt", "disc-agent.log"):
    p = Path(r"C:\mud") / name
    st = p.stat()
    print(name, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"), st.st_size)
print("=== mapgo ===")
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-12:]))
print("=== cmds ===")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-1800:].decode("utf-8", "replace")
print("=== console ===")
print(raw)
print("=== agent log ===")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace"))
