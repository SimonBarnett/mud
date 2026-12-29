"""Watch one walk or ritual and wake the agent on a stall, fault, or crash.

A stall is a live ritual whose log, commands, and console have all been
quiet for STALL_SEC. The monitor sends no Discworld commands.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import exit_stall
import horse_stall
import minimap_stall
import ritual_stall

ROOT = Path(__file__).resolve().parent
KIND = (sys.argv[1] if len(sys.argv) > 1 else "ritual").strip().lower()
PID = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0
LOG = ROOT / ("mapgo.log" if KIND in {"speedwalk", "hunt", "route", "survey", "walk"} else "ritual.log")
CMDS = ROOT / "cmds.txt"
CONSOLE = ROOT / "play-console.txt"
STALL_SEC = 120
FAIL_MARKS = ("FAULT", "HALT", "MAPFAULT", "Traceback")
DONE_MARKS = ("DONE",)
MAPGO_KINDS = {"speedwalk", "hunt", "route", "survey", "walk"}
LOST_GRACE_SEC = 20


def stamp(path: Path) -> tuple[int, int]:
    try:
        info = path.stat()
    except OSError:
        return (0, 0)
    return (info.st_mtime_ns, info.st_size)


def tail(path: Path, limit: int = 4000) -> str:
    try:
        with path.open("rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            handle.seek(max(0, size - limit))
            data = handle.read()
    except OSError:
        return ""
    return data.decode("utf-8", errors="replace")


def current_run() -> str:
    """Log text for this ritual only. Older FAULT and DONE lines stay out."""
    try:
        text = LOG.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    marker = f"START {KIND} {PID}"
    at = text.rfind(marker)
    if at >= 0:
        return text[at:]
    # mapgo.log is cleared when the walker starts, so the whole file is this run.
    return text


def failed(text: str) -> str:
    for line in text.splitlines():
        # A wake line can quote an earlier fault. That quote is not a new failure.
        if " WAKE " in line:
            continue
        if any(mark in line for mark in FAIL_MARKS):
            return line.strip()
    return ""


def finished(text: str) -> bool:
    return any(mark in text for mark in DONE_MARKS)


def console_tail(limit: int = 80000) -> str:
    try:
        with CONSOLE.open("rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            handle.seek(max(0, size - limit))
            data = handle.read()
    except OSError:
        return ""
    return data.decode("utf-8", errors="replace")


def recovering_horse(text: str) -> bool:
    """True while the hunt has stopped to recover the horse and has not finished."""
    at = text.rfind("STALL lost horse")
    if at < 0:
        return False
    later = text[at:]
    return "HORSE recovered" not in later and "FAULT lost horse" not in later


def main() -> None:
    ritual_stall.MONITOR_PID.write_text(str(__import__("os").getpid()), encoding="utf-8")
    last = (stamp(LOG), stamp(CMDS), stamp(CONSOLE))
    quiet_from = time.time()
    lost_from = 0.0
    map_from = 0.0
    exit_from = 0.0
    woke = False
    try:
        while ritual_stall._alive(PID):
            text = current_run()
            reason = failed(text)
            if reason and not woke:
                ritual_stall.wake(KIND, reason)
                woke = True
                return
            if minimap_stall.missing():
                if map_from == 0.0:
                    map_from = time.time()
                elif not woke and time.time() - map_from >= minimap_stall.GRACE_SEC:
                    ritual_stall.wake(KIND, "missing minimap image")
                    woke = True
                    return
            else:
                map_from = 0.0
            exit_now = exit_stall.compare()
            if exit_now.get("ready") and exit_now.get("mismatch"):
                if exit_from == 0.0:
                    exit_from = time.time()
                elif not woke and time.time() - exit_from >= exit_stall.GRACE_SEC:
                    ritual_stall.wake(KIND, exit_stall.reason(exit_now))
                    woke = True
                    return
            else:
                exit_from = 0.0
            if KIND in MAPGO_KINDS and horse_stall.horse_lost(console_tail()):
                if recovering_horse(text):
                    lost_from = 0.0
                elif lost_from == 0.0:
                    lost_from = time.time()
                elif not woke and time.time() - lost_from >= LOST_GRACE_SEC:
                    ritual_stall.wake(KIND, "lost horse")
                    woke = True
                    return
            else:
                lost_from = 0.0
            now = (stamp(LOG), stamp(CMDS), stamp(CONSOLE))
            if now != last:
                last = now
                quiet_from = time.time()
            elif not woke and time.time() - quiet_from >= STALL_SEC:
                ritual_stall.wake(KIND, f"unexpected wait of {STALL_SEC}s")
                woke = True
                return
            time.sleep(2)
        text = current_run()
        reason = failed(text)
        # Spectator cancel writes mapgo.stop and force-kills the walker, so the
        # log never gets HALT or DONE. That stop is intentional.
        cancelled = (
            KIND in {"speedwalk", "hunt", "route", "survey", "walk"} and (ROOT / "mapgo.stop").exists()
        ) or (KIND == "itemhunt" and (ROOT / "itemhunt.stop").exists())
        if cancelled:
            return
        if reason:
            ritual_stall.wake(KIND, reason)
        elif not finished(text):
            ritual_stall.wake(KIND, "ritual crashed or stopped without finishing")
    finally:
        try:
            if ritual_stall.MONITOR_PID.exists() and ritual_stall.MONITOR_PID.read_text(encoding="utf-8").strip() == str(__import__("os").getpid()):
                ritual_stall.MONITOR_PID.unlink()
        except OSError:
            pass


if __name__ == "__main__":
    main()
