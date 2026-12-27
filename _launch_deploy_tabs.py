"""Start the disc tab deploy detached so it survives the host restart."""
import subprocess
from pathlib import Path

log = Path(r"C:\mud\_deploy-disc-tabs.log")
if log.exists():
    log.unlink()
subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", r"C:\mud\_deploy_disc_tabs.py"],
    cwd=r"C:\mud",
    creationflags=0x00000008 | 0x08000000 | 0x00000200,
)
print("DEPLOY launched")
