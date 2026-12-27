"""Watch the Morpork hunt and remedy a stall.

A stall is a FAULT, a HALT, an idle disconnect, or a live hunt that stops
making progress. The monitor looks, rejoins the route when one forward exit
is clear, and resumes. It does not resume a corpse, and it does not restart
a hunt that was stopped without a fault.
"""
import ctypes
import subprocess
import sys
import time
from pathlib import Path

import disc_db
import hunt_loop as h

ROOT = Path(r"C:\mud")
LOG = ROOT / "morpork.log"
CONSOLE = ROOT / "play-console.txt"
CMDS = ROOT / "cmds.txt"
PIDFILE = ROOT / "morpork.pid"
PYTHON = sys.executable
PID = int(sys.argv[1])
SEEN = set()
BACK = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "northeast": "southwest",
    "southwest": "northeast",
    "northwest": "southeast",
    "southeast": "northwest",
}


def alive(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def tail(path: Path, n: int) -> str:
    if not path.exists():
        return ""
    return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:])


def log_lines() -> list[str]:
    if not LOG.exists():
        return []
    return LOG.read_text(encoding="utf-8", errors="replace").splitlines()


def last_completed() -> int:
    done = 0
    for line in log_lines():
        parts = line.split()
        if len(parts) >= 3 and parts[0].isdigit() and parts[2] in ("ok", "skip", "store", "bail"):
            done = int(parts[0])
    return done


def console_tail() -> str:
    if not CONSOLE.exists():
        return ""
    data = CONSOLE.read_bytes()[-12000:]
    return h.plain(data.decode("utf-8", "replace")).lower()


def dead() -> bool:
    """True only if Barleyfold died after the latest resurrection."""
    text = console_tail()
    start = 0
    for marker in (
        "inventory regeneration complete",
        "you feel solid",
        "the world rearranges",
    ):
        at = text.rfind(marker)
        if at > start:
            start = at
    recent = text[start:]
    return any(
        phrase in recent
        for phrase in (
            "disembodied",
            "you are dead",
            "you're dead",
            "you die",
        )
    )


def session_down() -> bool:
    # Helm chatter can say "idled out" while Barleyfold is still in the room.
    # The server idle message is "You idled out, sorry."
    text = console_tail()
    idle = text.rfind("you idled out")
    login = max(
        text.rfind("inventory regeneration complete"),
        text.rfind("obvious exit"),
    )
    return idle >= 0 and idle > login


def reconnect() -> None:
    print("REMEDY reconnect", flush=True)
    subprocess.Popen(
        [PYTHON, "-u", "play_session.py"],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 40
    while time.time() < deadline:
        text = console_tail()
        if "inventory regeneration complete" in text or "obvious exit" in text:
            if "you idled out" not in text[-500:]:
                return
        time.sleep(0.5)
    raise RuntimeError("reconnect failed")


def room() -> str:
    h.send("look", timeout=20)
    return h.latest_room(h.console())


def rejoin(done: int) -> int:
    """Walk the single forward exit until the saved next step is possible.

    Returns the completed-step count to resume from.
    """
    steps = disc_db.load_route("Morpork")
    here = room()
    exits = h.exits_of(here)
    if done < len(steps) and steps[done] in exits:
        return done
    walked = []
    last = ""
    for line in reversed(log_lines()):
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit():
            last = parts[1]
            break
    for _ in range(6):
        exits = h.exits_of(here)
        if done < len(steps) and steps[done] in exits and not walked:
            return done
        back = BACK.get(last, "")
        forward = [step for step in exits if step != back]
        if len(forward) != 1:
            raise RuntimeError(f"no single forward exit {exits}")
        step = forward[0]
        print(f"REMEDY {step}", flush=True)
        h.send(step, timeout=20)
        walked.append(step)
        last = step
        here = h.latest_room(h.console())
        if not h.exits_of(here):
            here = room()
        # The failed step was meant to enter the room where the following
        # saved step is an exit. Keep walking until that following step fits.
        if done + 1 < len(steps) and steps[done + 1] in h.exits_of(here):
            break
        if done + 1 >= len(steps):
            break
    else:
        raise RuntimeError("rejoin did not reach the route")

    if walked:
        note = "monitor rejoin after stalled step"
        fixed = steps[:done] + [(step, note) for step in walked] + steps[done + 1 :]
        purpose, notes = disc_db.route_meta("Morpork")
        disc_db.save_route("Morpork", fixed, purpose, "Morpork", notes)
        print(f"REMEDY route {' '.join(walked)}", flush=True)
        return done + len(walked)
    return done


def resume(done: int) -> int:
    global PID, SEEN
    print(f"REMEDY resume {done}", flush=True)
    proc = subprocess.Popen(
        [PYTHON, "-u", str(ROOT / "_morpork.py"), str(done)],
        cwd=str(ROOT),
    )
    time.sleep(1.5)
    PID = proc.pid
    if PIDFILE.exists():
        try:
            PID = int(PIDFILE.read_text(encoding="utf-8").strip() or PID)
        except ValueError:
            pass
    SEEN = set()
    return PID


def stop_hunt() -> None:
    if alive(PID):
        subprocess.run(["taskkill", "/PID", str(PID), "/F"], capture_output=True)
        time.sleep(0.4)


def remedy(reason: str) -> None:
    print(f"REMEDY {reason}", flush=True)
    stop_hunt()
    if dead():
        print("FAULT dead", flush=True)
        raise SystemExit(2)
    if session_down():
        reconnect()
    if dead():
        print("FAULT dead", flush=True)
        raise SystemExit(2)
    done = last_completed()
    try:
        done = rejoin(done)
    except Exception as exc:
        print(f"FAULT remedy {exc}", flush=True)
        raise SystemExit(2)
    resume(done)


def cmds_size() -> int:
    if not CMDS.exists():
        return 0
    return CMDS.stat().st_size


def main() -> None:
    global PID
    last_size = CONSOLE.stat().st_size if CONSOLE.exists() else 0
    last_change = time.time()
    last_cmds = cmds_size()
    last_cmd_at = time.time()
    while True:
        lines = log_lines()
        text = console_tail()
        size = CONSOLE.stat().st_size if CONSOLE.exists() else 0
        if size != last_size:
            last_size = size
            last_change = time.time()
        for line in lines:
            if line == "SOLD" and line not in SEEN:
                SEEN.add(line)
                print(line, flush=True)
            if line == "CIRCUIT DONE":
                print(line, flush=True)
                raise SystemExit(0)
            if (line.startswith("FAULT") or line.startswith("HALT")) and line not in SEEN:
                SEEN.add(line)
                print(line, flush=True)
                remedy(line)
                last_change = time.time()
                last_cmds = cmds_size()
                last_cmd_at = time.time()
                break
        if "CIRCUIT DONE" in lines:
            continue
        if dead():
            stop_hunt()
            print("FAULT dead", flush=True)
            raise SystemExit(2)
        if session_down():
            remedy("idled out")
            last_change = time.time()
            last_cmds = cmds_size()
            last_cmd_at = time.time()
            continue
        now_cmds = cmds_size()
        if now_cmds != last_cmds:
            last_cmds = now_cmds
            last_cmd_at = time.time()
        # A fight can run past 60 seconds with no new command while the
        # console is still printing combat. That is not a stall.
        if (
            alive(PID)
            and time.time() - last_cmd_at >= 60
            and time.time() - last_change >= 60
        ):
            remedy("no commands for 60 seconds")
            last_change = time.time()
            last_cmds = cmds_size()
            last_cmd_at = time.time()
            continue
        if not alive(PID):
            end = " | ".join(lines[-6:])
            if "CIRCUIT DONE" in lines:
                print("CIRCUIT DONE", flush=True)
                raise SystemExit(0)
            # Not dead, so a stopped or stalled hunt is restarted.
                remedy(f"hunt exited {end}")
                last_change = time.time()
                last_cmds = cmds_size()
                last_cmd_at = time.time()
                continue
        time.sleep(2)


if __name__ == "__main__":
    main()
