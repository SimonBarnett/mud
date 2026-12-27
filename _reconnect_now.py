import datetime
import subprocess
import time
from pathlib import Path

console = Path(r"C:\mud\play-console.txt")
tail = console.read_bytes()[-800:].decode("utf-8", "replace")
print("before tail ends:")
print(tail[-400:])
if "Enter your password:" not in tail and "Enter password:" not in tail:
    print("NOT_AT_PASSWORD")
    raise SystemExit(2)

# Stop only the stuck play session. Leave spectator running.
subprocess.run(["taskkill", "/PID", "9016", "/F"], capture_output=True, text=True, creationflags=0x08000000)
time.sleep(1)

flags = 0x08000000 | 0x00000008 | 0x00000200
proc = subprocess.Popen(
    [r"C:\Python\Python312\python.exe", "-u", r"C:\mud\play_session.py"],
    cwd=r"C:\mud",
    creationflags=flags,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
print("started", proc.pid)

deadline = time.time() + 70
landed = False
while time.time() < deadline:
    time.sleep(2)
    text = console.read_bytes()[-6000:].decode("utf-8", "replace").lower()
    if "inventory regeneration complete" in text and "obvious exit" in text:
        landed = True
        break
    if "login failed" in text or "password incorrect" in text[-500:]:
        print("LOGIN_PROBLEM")
        break

print("landed", landed, "alive", proc.poll())
print("console mtime", datetime.datetime.fromtimestamp(console.stat().st_mtime).strftime("%H:%M:%S"))
print(console.read_bytes()[-1800:].decode("utf-8", "replace"))
