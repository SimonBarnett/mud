"""Wake the agent when the live room exits do not match the map room exits.

This watcher sends no Discworld commands.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import daftjunk_minimap
import disc_db
import quow_map
import ritual_stall

ROOT = Path(__file__).resolve().parent
CONSOLE = ROOT / "play-console.txt"
MAPGO_LOG = ROOT / "mapgo.log"
MAPGO_PID = ROOT / "mapgo.pid"
PIDFILE = ROOT / "exit-stall.pid"
GRACE_SEC = 10
STEP_RE = re.compile(
    r"^(\d+)\s+(northeast|northwest|southeast|southwest|north|south|east|west|up|down)\b",
    re.I,
)
ROUTE_RE = re.compile(r"^ROUTE\s+(\S+)\s+steps=\d+\s+start=(\d+)\s*$", re.I)


def _norm(exits: set[str]) -> set[str]:
    found = set()
    for name in exits:
        text = name.strip().lower()
        if text.startswith("journey "):
            text = text.split()[-1]
        found.add(text)
    return found


def _short(direction: str) -> str:
    text = (direction or "").strip().lower()
    return quow_map.COMPASS.get(text, text)


def _mapgo_alive() -> bool:
    try:
        pid = int(MAPGO_PID.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return False
    return ritual_stall._alive(pid)


def _move_arrived(direction: str) -> bool:
    """True when the latest look is after the logged hunt step."""
    try:
        with CONSOLE.open("rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            # A shop sale and horse care can push the move echo past 24000 bytes.
            handle.seek(max(0, size - 200000))
            raw = handle.read().decode("utf-8", errors="replace")
    except OSError:
        return False
    low = raw.lower()
    move_at = low.rfind(f">> '{direction.lower()}'")
    look_at = low.rfind("obvious exit")
    return move_at >= 0 and look_at > move_at


def next_hunt_direction() -> str:
    """Next hunt direction still needed from the current room, or empty."""
    if not _mapgo_alive():
        return ""
    try:
        lines = MAPGO_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    route = ""
    start = 0
    last_no = 0
    last_dir = ""
    for line in lines:
        text = line.strip()
        matched = ROUTE_RE.match(text)
        if matched:
            route = matched.group(1)
            start = int(matched.group(2))
            last_no = 0
            last_dir = ""
            continue
        step = STEP_RE.match(text)
        if step:
            last_no = int(step.group(1))
            last_dir = step.group(2).lower()
    if not route:
        return ""
    steps = disc_db.load_route(route)
    if not steps:
        return ""
    if last_no <= 0:
        index = start
        if 0 <= index < len(steps):
            return (steps[index][0] or "").strip().lower()
        return ""
    if not _move_arrived(last_dir):
        return last_dir
    if last_no < len(steps):
        return (steps[last_no][0] or "").strip().lower()
    return ""


def compare() -> dict:
    """Wake only when the hunt's next direction is not a live exit."""
    try:
        with CONSOLE.open("rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            # Sale and horse-care text can push the shop look out of a short tail.
            handle.seek(max(0, size - 200000))
            data = handle.read()
    except OSError:
        return {"ready": False}
    raw = data.decode("utf-8", errors="replace")
    block = daftjunk_minimap.room_block(raw)
    if not block or "obvious exit" not in block.lower():
        return {"ready": False}
    fix = {}
    fix_path = ROOT / "map-fix.json"
    try:
        fix = json.loads(fix_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fix = {}
    room_id = fix.get("room_id") or ""
    if not room_id:
        return {"ready": False}
    quow_map.load()
    live = _norm(quow_map.printed_exits(block))
    mapped = _norm(quow_map.compass_exits(room_id))
    # Quow omits the travelling shop doorway. While the look prints that
    # door, the placed room still matches when the other exits agree.
    shop = quow_map.shop_door_exit(block)
    if shop and shop in live:
        mapped.add(shop)
    if not live or not mapped:
        return {"ready": False}
    live_list = sorted(live)
    map_list = sorted(mapped)
    nxt = next_hunt_direction()
    if not nxt:
        return {"ready": False}
    wanted = _short(nxt)
    # The hunt can only take the next step when that exit is printed here.
    mismatch = wanted not in live and nxt not in live
    return {
        "ready": True,
        "mismatch": mismatch,
        "live": live_list,
        "map": map_list,
        "next": nxt,
        "room": fix.get("name") or room_id,
    }


def mismatch() -> bool:
    result = compare()
    return bool(result.get("ready") and result.get("mismatch"))


def reason(result: dict | None = None) -> str:
    result = result or compare()
    live = ",".join(result.get("live") or [])
    mapped = ",".join(result.get("map") or [])
    room = result.get("room") or ""
    nxt = result.get("next") or ""
    if nxt:
        return f"next hunt direction {nxt} missing: live {live} map {mapped} {room}".strip()
    return f"exits and map exits mismatch: live {live} map {mapped} {room}".strip()


def main() -> None:
    PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
    bad_from = 0.0
    woke_at = 0.0
    try:
        while True:
            result = compare()
            # A seed can disagree while the printed exits still match the map.
            # That is not an exit mismatch, and waking on it repeats the same
            # stall with identical live and map lists.
            if result.get("ready") and result.get("mismatch"):
                if bad_from == 0.0:
                    bad_from = time.time()
                elif time.time() - bad_from >= GRACE_SEC and time.time() - woke_at >= GRACE_SEC:
                    if not ritual_stall.WAKE.exists():
                        ritual_stall.wake("exits", reason(result))
                        woke_at = time.time()
            else:
                bad_from = 0.0
                woke_at = 0.0
            time.sleep(2)
    finally:
        try:
            if PIDFILE.exists() and PIDFILE.read_text(encoding="utf-8").strip() == str(os.getpid()):
                PIDFILE.unlink()
        except OSError:
            pass


if __name__ == "__main__":
    main()
    sys.exit(0)
