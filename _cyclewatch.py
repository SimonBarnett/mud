"""Watch the live route hunt and print a terminal event.

Prints DONE when the watched hunt finishes its circuit at Hatchett.
Prints ACTION_REQUIRED on FAULT, HALT, MAPFAULT, death, a dead hunt
process, a stall, low hit points, weapons sheathed mid-fight, a
forbidden interior, an idle-out, or a pest list that again names people.
SOLD and ordinary steps stay silent.
"""
import ctypes
import re
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
KIND = (sys.argv[1] if len(sys.argv) > 1 else "mapgo").strip().lower()
LOGS = {
    "mapgo": ROOT / "mapgo.log",
    "ankh": ROOT / "ankhhunt.log",
    "morpork": ROOT / "morpork.log",
}
PIDS = {
    "mapgo": ROOT / "mapgo.pid",
    "ankh": ROOT / "ankhhunt.pid",
    "morpork": ROOT / "morpork.pid",
}
DONE = {
    "mapgo": "DONE route",
    "ankh": "CIRCUIT DONE",
    "morpork": "CIRCUIT DONE",
}
CONSOLE = ROOT / "play-console.txt"
PESTS = ROOT / "pests.txt"
STALL_SEC = 180
PEOPLE = (
    "beggar",
    "boy",
    "brat",
    "child",
    "dwarf",
    "man",
    "sailor",
    "woman",
    "thief",
    "merchant",
)
FORBIDDEN = (
    "assassins' guild",
    "thieves' guild",
    "mended drum",
)


def alive(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def hunt_pid() -> int:
    path = PIDS.get(KIND)
    if path and path.exists():
        text = path.read_text(encoding="utf-8").strip()
        if text.isdigit():
            return int(text)
    if KIND == "mapgo" and len(sys.argv) > 2 and sys.argv[2].isdigit():
        return int(sys.argv[2])
    return 0


def tail_console(limit: int = 5000) -> str:
    if not CONSOLE.exists():
        return ""
    data = CONSOLE.read_bytes()
    text = data[-limit:].decode("utf-8", errors="replace")
    return re.sub(r"\x1b\[[0-9;]*m", "", text).lower()


def latest_hp(console: str) -> tuple[int, int] | None:
    found = None
    for match in re.finditer(r"hp:\s*(\d+)\s*\((\d+)\)", console):
        found = (int(match.group(1)), int(match.group(2)))
    return found


def fighting(console: str) -> bool:
    recent = console[-900:]
    if "you die" in recent or "you are not fighting" in recent:
        return False
    hp_at = recent.rfind("hp:")
    kill_at = max(recent.rfind("you kill"), recent.rfind("you are dead"))
    hit_at = max(
        recent.rfind(" at you"),
        recent.rfind("hits you"),
        recent.rfind("attacks you"),
    )
    return hp_at >= 0 and hp_at > kill_at and (hit_at > kill_at or hp_at > len(recent) - 500)


def sheathed_in_fight(console: str) -> bool:
    if not fighting(console):
        return False
    recent = console[-1200:]
    sheath = max(recent.rfind("you sheathe"), recent.rfind(">> 'sh'"))
    draw = max(
        recent.rfind("you draw"),
        recent.rfind("iai "),
        recent.rfind("with your cavalry sabre"),
        recent.rfind("with your klatchian steel club"),
    )
    return sheath > draw and sheath >= 0


def forbidden_room(console: str) -> str:
    cut = console.rfind("obvious exit")
    if cut < 0:
        return ""
    room = console[max(0, cut - 1600) : cut]
    # A street that only mentions the Drum is still a street.
    if "there are" in room and "exit" in console[cut : cut + 80]:
        for phrase in FORBIDDEN:
            if phrase in room and "outside" not in room and "entrance" not in room:
                if phrase == "mended drum" and "street" in room:
                    continue
                # A bridge or street can name the guild in the distance.
                if re.search(
                    rf"(?:to the (?:north|south|east|west|northeast|northwest|southeast|southwest) is the |facing the |back of the |far to the \w+ lies the ){re.escape(phrase)}",
                    room,
                ):
                    continue
                if phrase != "mended drum" and (
                    "street" in room or "parade" in room or "road" in room or "bridge" in room
                ):
                    continue
                return phrase
    return ""


def pests_named_people() -> str:
    if not PESTS.exists():
        return ""
    words = {
        line.strip().lower()
        for line in PESTS.read_text(encoding="utf-8", errors="replace").splitlines()
        if line.strip()
    }
    hit = sorted(words.intersection(PEOPLE))
    return ",".join(hit)


def main() -> None:
    log = LOGS[KIND]
    seen = log.stat().st_size if log.exists() else 0
    last_progress = time.time()
    while True:
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
        if len(text) < seen:
            seen = 0
        chunk = text[seen:]
        if chunk:
            seen = len(text)
            last_progress = time.time()
        for line in chunk.splitlines():
            low = line.lower()
            if line.strip() == DONE[KIND] or low.startswith("done route"):
                print("DONE " + line.strip(), flush=True)
                raise SystemExit(0)
            if low.startswith("fault") or low.startswith("halt") or low.startswith("mapfault"):
                print("ACTION_REQUIRED " + line.strip(), flush=True)
                raise SystemExit(2)
        console = tail_console()
        recent = console[-1500:]
        if "you idled out" in recent:
            print("ACTION_REQUIRED idled out", flush=True)
            raise SystemExit(2)
        died = re.search(r"you die\b|you are dead\b|you have died(?! \d+ times)", recent)
        if died:
            print("ACTION_REQUIRED death", flush=True)
            raise SystemExit(2)
        bad = forbidden_room(console)
        if bad:
            print("ACTION_REQUIRED forbidden " + bad, flush=True)
            raise SystemExit(2)
        people = pests_named_people()
        if people:
            print("ACTION_REQUIRED pests " + people, flush=True)
            raise SystemExit(2)
        hp = latest_hp(console)
        if hp and hp[1] > 0 and hp[0] * 10 < hp[1] * 7 and fighting(console):
            print(f"ACTION_REQUIRED low hp {hp[0]}/{hp[1]}", flush=True)
            raise SystemExit(2)
        if sheathed_in_fight(console):
            print("ACTION_REQUIRED sheathed in fight", flush=True)
            raise SystemExit(2)
        pid = hunt_pid()
        if pid and not alive(pid):
            body = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
            if DONE[KIND] in body or "DONE route" in body or "DONE hunt" in body:
                print("DONE hunt exited after circuit", flush=True)
                raise SystemExit(0)
            print("ACTION_REQUIRED hunt exited", flush=True)
            raise SystemExit(2)
        if time.time() - last_progress > STALL_SEC and not fighting(console):
            print("ACTION_REQUIRED stall", flush=True)
            raise SystemExit(2)
        time.sleep(10)


if __name__ == "__main__":
    main()
