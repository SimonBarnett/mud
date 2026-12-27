from pathlib import Path
import time
import subprocess

stop = Path(r"C:\mud\mapgo.stop")
stop.write_text("stop\n", encoding="utf-8")
print("wrote stop")
deadline = time.time() + 8
while time.time() < deadline:
    r = subprocess.run(["tasklist", "/FI", "PID eq 1860", "/FO", "CSV", "/NH"], capture_output=True, text=True)
    if "1860" not in r.stdout:
        print("walker stopped")
        break
    time.sleep(0.4)
else:
    subprocess.run(["taskkill", "/PID", "1860", "/F"], capture_output=True, text=True)
    print("killed 1860")
