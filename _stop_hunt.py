"""Stop only the mapgo hunt writer. Leave the play session up."""
import subprocess
import time
from pathlib import Path

pid_path = Path(r"C:\mud\mapgo.pid")
pid = pid_path.read_text(encoding="utf-8").strip() if pid_path.exists() else ""
print("pidfile", pid)
if not pid.isdigit():
    raise SystemExit("no hunt pid")
# Confirm the pid is the mapgo walker before killing it.
out = subprocess.check_output(
    ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
    text=True,
    errors="replace",
)
print(out)
subprocess.check_call(["taskkill", "/PID", pid, "/F"])
Path(r"C:\mud\mapgo.stop").write_text("stop\n", encoding="utf-8")
time.sleep(0.5)
print("killed", pid)
