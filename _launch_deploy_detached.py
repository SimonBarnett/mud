import subprocess
from pathlib import Path

log = Path(r"C:\mud\disc-deploy-launch.txt")
# Detach from the agent process tree so stopping disc.exe cannot kill the deploy.
flags = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW
proc = subprocess.Popen(
    [r"C:\Python\Python312\python.exe", "-u", r"C:\mud\_deploy_disc_agentfix.py"],
    cwd=r"C:\mud",
    creationflags=flags,
    close_fds=True,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
log.write_text("launched pid " + str(proc.pid) + "\n", encoding="utf-8")
print("launched", proc.pid)
