"""Replace disc.exe with the published host. Survives the disc-hosted agent restart."""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

src = Path(r"C:\mud\host\app")
dst = Path(r"C:\mud")
log = Path(r"C:\mud\_deploy-disc-tabs.log")
flags = 0x08000000


def write(line: str) -> None:
    with log.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def disc_running() -> bool:
    check = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq disc.exe"],
        capture_output=True,
        text=True,
        creationflags=flags,
    )
    return "disc.exe" in check.stdout


write("deploy start")
subprocess.run(["taskkill", "/IM", "disc.exe", "/F"], capture_output=True, text=True, creationflags=flags)
deadline = time.time() + 10
while time.time() < deadline and disc_running():
    time.sleep(0.3)
if disc_running():
    write("FAULT disc.exe still running")
    raise SystemExit(2)

for name in ("disc.exe", "disc.dll", "disc.pdb"):
    shutil.copy2(src / name, dst / name)
    write(f"COPIED {name} {(dst / name).stat().st_size}")

dll = (dst / "disc.dll").read_bytes().decode("utf-16le", errors="ignore")
if "Aliases" not in dll or "Sell loot" not in dll or "reset-steps" not in dll:
    write("FAULT copied dll missing tabs")
    raise SystemExit(2)

subprocess.Popen(
    [str(dst / "disc.exe")],
    cwd=str(dst),
    creationflags=0x00000008 | 0x00000200,
)
write("STARTED disc.exe")
