"""Publish the disc host, replace the running copy, and start it again.

This program is separate from disc.exe. Closing disc.exe stops the in-game
agent, so the update has to run from this script or its desktop shortcut.
The play session and spectator stay up.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
SRC = ROOT / "host" / "app"
PROJECT = ROOT / "host" / "DiscHost.csproj"
LOG = ROOT / "update-disc.log"
FLAGS = 0x08000000
HOST_FILES = (
    "disc.exe",
    "disc.dll",
    "disc.pdb",
    "disc.deps.json",
    "disc.runtimeconfig.json",
)
WEB_FILES = ("terminal.html", "xterm.js", "xterm.css")


def log(line: str) -> None:
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(f"{stamp} {line}\n")


def run(command: list[str], timeout: float | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
        creationflags=FLAGS,
    )


def process_running(image: str) -> bool:
    check = run(["tasklist", "/FI", f"IMAGENAME eq {image}"])
    return image.lower() in check.stdout.lower()


def play_session_running() -> bool:
    check = run(
        [
            "powershell",
            "-NoProfile",
            "-WindowStyle",
            "Hidden",
            "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'play_session\\.py' } | Select-Object -ExpandProperty ProcessId",
        ]
    )
    return bool(check.stdout.strip())


def stop_disc() -> None:
    if not process_running("disc.exe"):
        log("disc.exe already stopped")
        return
    run(["taskkill", "/IM", "disc.exe", "/F"])
    deadline = time.time() + 15
    while time.time() < deadline and process_running("disc.exe"):
        time.sleep(0.3)
    if process_running("disc.exe"):
        raise RuntimeError("disc.exe is still running")
    log("stopped disc.exe")


def start_disc() -> None:
    subprocess.Popen(
        [str(ROOT / "disc.exe")],
        cwd=str(ROOT),
        creationflags=0x00000008 | 0x00000200,
    )
    deadline = time.time() + 15
    while time.time() < deadline:
        if process_running("disc.exe"):
            log("started disc.exe")
            return
        time.sleep(0.3)
    raise RuntimeError("disc.exe did not start")


def publish() -> None:
    log("publish start")
    result = run(
        [
            "dotnet",
            "publish",
            str(PROJECT),
            "-c",
            "Release",
            "-o",
            str(SRC),
        ],
        timeout=180,
    )
    if result.returncode != 0:
        detail = (result.stdout + "\n" + result.stderr).strip()
        raise RuntimeError("publish failed\n" + detail[-1500:])
    missing = [name for name in HOST_FILES if not (SRC / name).exists()]
    if missing:
        raise RuntimeError("publish missing " + ", ".join(missing))
    log("publish done")


def copy_build() -> None:
    for name in HOST_FILES:
        shutil.copy2(SRC / name, ROOT / name)
        log(f"copied {name}")
    web_src = SRC / "web"
    web_dst = ROOT / "web"
    web_dst.mkdir(parents=True, exist_ok=True)
    for name in WEB_FILES:
        source = web_src / name
        if source.exists():
            shutil.copy2(source, web_dst / name)
            log(f"copied web/{name}")


def main() -> int:
    log("update start")
    stopped = False
    try:
        publish()
        stop_disc()
        stopped = True
        copy_build()
        start_disc()
        if not play_session_running():
            log("WARN play_session.py is not running")
        log("update done")
        return 0
    except Exception as exc:
        log(f"FAULT {exc}")
        if stopped and not process_running("disc.exe") and (ROOT / "disc.exe").exists():
            try:
                start_disc()
                log("restarted disc.exe after fault")
            except Exception as restart_exc:
                log(f"FAULT restart {restart_exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
