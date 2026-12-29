"""Walkers started from the spectator full-screen map.

Speedwalk sets alias spw and sends it. Before that alias, look me is
checked for broken bones. Hunt walks that path and fights
intervening rooms. Route hunt walks a saved hunt. Survey maps streets
with map door text. This script sends Discworld commands.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

import daftjunk_minimap
import disc_db
import horse_stall
import hunt_loop as h
import quow_map
import ritual_stall

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "mapgo.log"
PIDFILE = ROOT / "mapgo.pid"
STOPFILE = ROOT / "mapgo.stop"
RESET_STEPS = ROOT / "reset-steps.json"

BACK = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "northeast": "southwest",
    "southwest": "northeast",
    "northwest": "southeast",
    "southeast": "northwest",
    "up": "down",
    "down": "up",
}
DIR_ORDER = (
    "north",
    "northeast",
    "east",
    "southeast",
    "south",
    "southwest",
    "west",
    "northwest",
    "up",
    "down",
)
COMPASS = set(DIR_ORDER)
MAX_SURVEY = 2500

# Circuit hunts. Other saved routes are movement triggers, not route hunts.
ROUTE_HUNTS = ("Ankh", "Morpork", "Ankh-Morpork")
PALACE_LOBBY = "d5b54f04904f81f73dbec4da0bd5d263b3910d77"
PALACE_LOBBY_PHRASES = (
    "entrance to the headquarters",
    "robert hatchett",
    "lobby of the palace guard",
)

KNOWN_STARTS = (
    (
        (
            "starts at hatchett",
            "starts at the palace guard",
            "palace guard entrance",
            "headquarters entrance",
        ),
        ("entrance to the headquarters", "robert hatchett", "lobby of the palace guard"),
    ),
    (
        ("starts inside sartorn", "start inside sartorn", "start inside sartorn and son"),
        ("sartorn",),
    ),
    (
        ("starts at the leatherworking tent", "leatherworking tent"),
        ("leatherworking tent", "griffith cwlyd"),
    ),
    (
        (
            "leave the quaint store",
            "out of the quaint filigree",
            "out of the filigree street general store",
            "starts in the filigree",
        ),
        ("quaint store", "filigree street general store"),
    ),
)


def log(line: str) -> None:
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def stopped() -> bool:
    return STOPFILE.exists()


def check_stop() -> None:
    if stopped():
        log("HALT cancel")
        raise SystemExit(0)


def console_text() -> str:
    return h.console()


def current_fix() -> dict:
    text = console_text()
    fix = daftjunk_minimap.locate(text)
    if not fix.get("room_id"):
        fix = daftjunk_minimap.locate(text)
    if not fix.get("room_id"):
        held = held_map_fix(text)
        if held:
            return held
    return fix


def held_map_fix(text: str) -> dict:
    """Use the spectator's placed room when a fresh locate misses it.

    A street of look-alike rooms can leave locate with no room id. The
    spectator fix is usable only while the live exits still match that room.
    """
    try:
        held = json.loads((ROOT / "map-fix.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    room_id = held.get("room_id") or ""
    if not room_id:
        return {}
    block = daftjunk_minimap.room_block(text)
    if not block or not quow_map.arrival_confirms(room_id, block):
        return {}
    live = quow_map.printed_exits(block)
    mapped = quow_map.compass_exits(room_id)
    if not live or live != mapped:
        return {}
    place = quow_map.place_of(room_id) or {}
    if not place:
        return {}
    street = (place.get("name") or "").lower().split(",")[0].strip()
    prose = " ".join(block.lower().split())
    if street and street not in prose:
        # A look can name the street without repeating the whole Quow short.
        # Blood Alley says "Blood Alley" and "Flaming Cabbage", not the full
        # short "blood alley just outside the flaming cabbage".
        generic = {
            "street", "road", "lane", "avenue", "outside", "inside",
            "north", "south", "east", "west", "corner", "junction", "just",
        }
        words = [
            word
            for word in re.findall(r"[a-z']+", street)
            if len(word) >= 5 and word not in generic
        ]
        named = quow_map.seed(block) or quow_map.cold_room(block)
        if named != room_id and not any(word in prose for word in words):
            return {}
    return {
        "room_id": room_id,
        "name": place.get("name") or held.get("name") or "",
        "map": place.get("map") or "",
        "x": place.get("x"),
        "y": place.get("y"),
    }


MOVE_WORDS = set(BACK) | {
    "n",
    "s",
    "e",
    "w",
    "ne",
    "nw",
    "se",
    "sw",
    "u",
    "d",
    "backward",
    "out",
    "in",
    "enter",
    "go",
    "climb",
}


def moved_since_room(text: str) -> bool:
    """True when a room-changing command was sent after the last room text."""
    # Loot and score output can push the arrival text past 8000 characters.
    # Keep enough tail to see the room from the last move.
    text = text[-40000:] if len(text) > 40000 else text
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return True
    for match in re.finditer(r">> ['\"]([^'\"]*)['\"]", text[at:]):
        cmd = match.group(1).strip().lower()
        word = cmd.split()[0] if cmd else ""
        if cmd in MOVE_WORDS or word in MOVE_WORDS:
            return True
    return False


def kept_room() -> str:
    """Room text already printed for the room we are still standing in."""
    raw = h.console_tail()
    room = h.latest_room(raw)
    if "obvious exit" in h.plain(room).lower():
        return room
    kept = h.room_with_exits("")
    if "obvious exit" in h.plain(kept).lower() and not moved_since_room(raw):
        return kept
    return ""


def current_room() -> str:
    room = kept_room()
    if room:
        return room
    if h.still_fighting(h.console_tail()):
        return h.latest_room(console_text())
    h.send("look")
    return h.latest_room(console_text())


def exit_phrase(room: str) -> str:
    text = h.plain(room)
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return ""
    blob = text[at:].split(">")[0]
    blob = " ".join(blob.split())
    stop = blob.find(".")
    if stop >= 0:
        blob = blob[:stop]
    return blob.lower()


def printed_exits(room: str) -> list[str]:
    found = list(h.exits_of(room) or [])
    blob = exit_phrase(room)
    if not blob:
        return found
    for extra in ("backward", "out", "in", "leave"):
        if re.search(rf"\b{extra}\b", blob) and extra not in found:
            found.append(extra)
    # Market stalls and tents print the way in as "enter stall", not a compass step.
    for match in re.finditer(r"\benter [a-z][a-z'-]*(?: [a-z][a-z'-]*){0,3}", blob):
        phrase = match.group(0).strip()
        if phrase not in found:
            found.append(phrase)
    return found


def swim_only(direction: str, room: str) -> bool:
    """True when the room prints swim <dir> and not the bare direction."""
    blob = exit_phrase(room)
    if not blob or direction not in COMPASS:
        return False
    bare = re.search(rf"(?<!swim )\b{re.escape(direction)}\b", blob)
    swim = re.search(rf"\bswim {re.escape(direction)}\b", blob)
    return bool(swim and not bare)


def blocked(chunk: str) -> bool:
    low = h.plain(chunk).lower()
    return any(
        mark in low
        for mark in ("can't go", "cannot go", "locked", "doesn't work", "what?", "try something else", "closed")
    )


def look() -> str:
    """Use the room text already printed. Look only when that text is missing."""
    check_stop()
    return current_room()


def step_once(direction: str) -> str:
    """Take one printed exit. Do not open a door."""
    check_stop()
    room = current_room()
    exits = printed_exits(room)
    if "obvious exit" not in h.plain(room).lower():
        # A combat skip can leave the last slice with no exit line.
        room = current_room()
        exits = printed_exits(room)
    if not exits:
        # Combat text can hide the arrival. The last printed room still has
        # the exits, as when west onto Losing Street printed east and southwest.
        room = h.room_with_exits(room)
        exits = printed_exits(room)
    # Quow records a shop exit as a compass direction. The room itself prints
    # only backward, out, or in, so the planned step has to use that word.
    if direction not in exits:
        leave = [item for item in exits if item in ("backward", "out", "in")]
        compass = [item for item in exits if item not in ("backward", "out", "in")]
        if not compass and len(leave) == 1:
            direction = leave[0]
    printed = direction in exits or bool(
        direction and re.search(rf"\b{re.escape(direction)}\b", exit_phrase(room))
    )
    if not printed:
        log(f"FAULT {direction} not in {exits}")
        raise SystemExit(2)
    if swim_only(direction, room):
        log(f"FAULT {direction} is only a swim exit")
        raise SystemExit(2)
    chunk = h.send(direction)
    if blocked(chunk) and "obvious exit" not in h.plain(chunk).lower():
        log(f"FAULT blocked {direction}")
        raise SystemExit(2)
    # The movement reply is the room. Do not send look after the step.
    room = h.latest_room(chunk)
    if "obvious exit" in h.plain(room).lower():
        return room
    kept = kept_room()
    return kept or room


def draw_both() -> None:
    if not h.club_held() and not h.club_missing():
        h.draw_club_left()
    if not h.sabre_held():
        h.send("draw sabre")
    log("drew club and sabre")


def sell_mount_wanted() -> bool:
    """True when the Sell page Mount box is ticked."""
    try:
        data = json.loads(RESET_STEPS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(isinstance(data, dict) and data.get("sell_mount"))


def horse_room() -> str:
    """Use the room text already printed. Do not look again after a move."""
    check_stop()
    room = kept_room()
    if room:
        return room
    return current_room()


def keep_horse(room: str) -> str:
    """Stop, recover the horse, and return the room the hunt should continue from."""
    if h.still_fighting(h.console_tail()):
        return room
    return horse_stall.ensure(
        log,
        check_stop,
        horse_room,
        printed_exits,
        console_text,
        room,
    )


def sell_here(room: str) -> str:
    """Sell loot when the route is inside a general store, then stay for the exit step."""
    import _circhunt
    import _morpork

    if not _morpork.sell_stop(room):
        return room
    log("sell stop")
    _circhunt.sell_loot()
    log("SOLD")
    # The Sell page Mount tick means horse care runs after the sale.
    if sell_mount_wanted():
        import reset

        log("MOUNT after sell")
        try:
            reset.care_mount()
            log("MOUNT done")
        except SystemExit:
            log("MOUNT fault")
    return current_room()


def hunt_here(room: str) -> str:
    check_stop()
    if h.in_shop(room):
        log("skip shopkeeper")
        return ""
    with h.fight_anywhere():
        ended = h.fight_room(room)
    if ended == "bail":
        log("FAULT bail")
        raise SystemExit(2)
    if ended == "fled":
        log("FAULT fled")
        raise SystemExit(2)
    return ended or ""


# look me adds a line such as "He has broken left leg." Health me only
# reports hit points, so it cannot see a broken bone.
BROKEN_BONE = re.compile(
    r"(?:has|have)\s+broken\s+(?:left and right\s+)?(?:left\s+|right\s+)?(?:legs|leg|arms|arm)"
    r"|splint on broken\s+(?:left and right\s+)?(?:left\s+|right\s+)?(?:legs|leg|arms|arm)"
    r"|no state to be moving about with .{0,60}broken"
    r"|snaps the bones on your",
    re.I,
)


def look_me_block(chunk: str) -> str:
    """Description printed by look me, or empty when that reply is missing."""
    text = h.plain(chunk or "")
    low = text.lower()
    start = -1
    for marker in ("looking at yourself", "you see barleyfold"):
        at = low.find(marker)
        if at >= 0 and (start < 0 or at < start):
            start = at
    if start < 0:
        return ""
    return text[start:]


def broken_bone_line(text: str) -> str:
    """Broken-limb phrase from a look-me description, or empty."""
    blob = " ".join((text or "").split())
    matched = BROKEN_BONE.search(blob)
    if not matched:
        return ""
    return matched.group(0)


def refuse_broken_bones() -> None:
    """Stop a speedwalk when look me shows a broken limb."""
    check_stop()
    reply = h.send("look me", timeout=20)
    block = look_me_block(reply)
    if not block:
        log("FAULT could not check broken bones")
        raise SystemExit(2)
    hit = broken_bone_line(block)
    if hit:
        log("FAULT broken bones: " + hit)
        raise SystemExit(2)
    log("bones ok")


def alias_arrived(dest_id: str) -> bool:
    """True when the live room is the speedwalk destination."""
    fix = current_fix()
    if fix.get("room_id") == dest_id:
        return True
    block = daftjunk_minimap.room_block(console_text())
    if not block:
        return False
    # A finished alias can print the destination before placement catches up.
    return quow_map.seed(block) == dest_id or quow_map.cold_room(block) == dest_id


def wait_alias(dest_id: str, steps: int) -> None:
    # send("spw") returns on the first prompt, while the alias is still walking.
    # Four seconds a step expired on the 46-step bank walk just as it arrived.
    deadline = time.time() + max(60, steps * 8)
    while time.time() < deadline:
        check_stop()
        if alias_arrived(dest_id):
            return
        time.sleep(0.5)
    if alias_arrived(dest_id):
        return
    log("FAULT speedwalk did not arrive")
    raise SystemExit(2)


def do_speedwalk(dest_id: str) -> None:
    refuse_broken_bones()
    fix = current_fix()
    start_id = fix.get("room_id") or ""
    path = quow_map.shortest_path(start_id, dest_id)
    if path is None:
        log("FAULT no path")
        raise SystemExit(2)
    if not path:
        log("DONE already there")
        return
    alias = "alias spw " + ";".join(path)
    log(alias)
    h.send(alias, timeout=20)
    check_stop()
    log("spw")
    h.send("spw", timeout=max(40, len(path) * 4))
    wait_alias(dest_id, len(path))
    log("DONE speedwalk")


def quow_neighbour(room_id: str, direction: str) -> str:
    short = quow_map.COMPASS.get(direction, direction)
    return (quow_map._exits.get(room_id) or {}).get(short) or ""


def leave_exit(room: str) -> str:
    """Leave a room whose only printed exit is backward or out."""
    printed = printed_exits(room)
    if any(step in COMPASS for step in printed):
        return ""
    for step in ("backward", "out", "leave"):
        if step in printed:
            return step
    return ""


def hunt_choice(room_id: str, dest_id: str, room: str, last: str = "") -> tuple[str, int]:
    """Next printed exit toward dest, and the remaining step count."""
    printed = [
        step
        for step in printed_exits(room)
        if step in COMPASS and not swim_only(step, room)
    ]
    best: list[str] = []
    best_len = None
    for direction in DIR_ORDER:
        if direction not in printed:
            continue
        nxt = quow_neighbour(room_id, direction)
        if not nxt:
            continue
        if nxt == dest_id:
            length = 1
        else:
            rest = quow_map.shortest_path(nxt, dest_id)
            if rest is None:
                continue
            length = len(rest) + 1
        if best_len is None or length < best_len:
            best = [direction]
            best_len = length
        elif length == best_len:
            best.append(direction)
    if not best:
        return "", 0
    # A Quow path can start back the way we came when two exits are equal.
    # Taking that reverse walks the same two rooms forever.
    reverse = BACK.get(last, "")
    forward = [direction for direction in best if direction != reverse]
    choice = (forward or best)[0]
    # Quow may route through an exit this room does not print, so the way
    # back can look one step shorter. Keep a forward printed exit when it
    # still reaches the destination within one extra step.
    if last and choice == reverse:
        ahead: list[tuple[int, str]] = []
        for direction in DIR_ORDER:
            if direction not in printed or direction == reverse:
                continue
            nxt = quow_neighbour(room_id, direction)
            if not nxt:
                continue
            if nxt == dest_id:
                length = 1
            else:
                rest = quow_map.shortest_path(nxt, dest_id)
                if rest is None:
                    continue
                length = len(rest) + 1
            ahead.append((length, direction))
        if ahead:
            ahead.sort()
            if ahead[0][0] <= (best_len or 0) + 1:
                choice = ahead[0][1]
                best_len = ahead[0][0]
    return choice, best_len or 0


def _hunt_looping(recent: list[str]) -> bool:
    """True when the last placements repeat a 2-, 3-, or 4-room cycle."""
    for period in (2, 3, 4):
        need = period * 3
        if len(recent) < need:
            continue
        tail = recent[-need:]
        if tail[:period] == tail[period : period * 2] == tail[period * 2 :]:
            return True
    return False


def do_hunt(dest_id: str) -> None:
    """Plan the whole walk first, then follow that route without recomputing."""
    fix = current_fix()
    here_id = fix.get("room_id") or ""
    path = quow_map.shortest_path(here_id, dest_id) if here_id else None
    if path is None:
        log("FAULT no path")
        raise SystemExit(2)
    dest = quow_map.place_of(dest_id) or {}
    dest_name = dest.get("name") or dest_id
    log(f"HUNT {dest_name} steps={len(path)}")
    log("PLAN " + " ".join(path))
    if not path:
        log("DONE hunt")
        start_auto_reset()
        return
    room = look()
    room = keep_horse(room)
    hunt_here(room)
    room = keep_horse(room)
    # A stale start room can plan a street walk while the character is
    # already in the stable. The paddock then prints only east, and the
    # second west faults. Replan when the live exits are not this room.
    live = set(printed_exits(room))
    if here_id and live and not quow_map.exits_agree(here_id, room):
        fix = current_fix()
        fresh = fix.get("room_id") or ""
        if fresh and fresh != here_id and quow_map.exits_agree(fresh, room):
            here_id = fresh
            path = quow_map.shortest_path(here_id, dest_id)
            if path is None:
                log("FAULT no path")
                raise SystemExit(2)
            log("REPLAN " + (fix.get("name") or here_id))
            log("PLAN " + " ".join(path))
        elif path and path[0] not in live:
            log(f"FAULT {path[0]} not in {sorted(live)}")
            raise SystemExit(2)
    for step_no, direction in enumerate(path, start=1):
        check_stop()
        room = keep_horse(room)
        log(f"{step_no} {direction}")
        room = step_once(direction)
        nxt = quow_neighbour(here_id, direction)
        if nxt:
            here_id = nxt
        room = keep_horse(room)
        if step_no < len(path):
            ended = hunt_here(room)
            if ended == "unprovoked":
                log("unprovoked")
            room = keep_horse(room)
    if here_id != dest_id:
        log("FAULT hunt did not arrive")
        raise SystemExit(2)
    log("DONE hunt")
    start_auto_reset()


def resolve_route(name: str) -> str:
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM dbo.route WHERE name = ?", name)
        if cur.fetchone():
            return name
        cur.execute(
            """
            SELECT r.name
            FROM dbo.hunt h
            JOIN dbo.route r ON r.route_id = h.route_id
            WHERE h.name = ?
            """,
            name,
        )
        row = cur.fetchone()
        return row[0] if row and row[0] else name


def do_route(name: str, start: int = 0) -> None:
    if name not in ROUTE_HUNTS:
        log("FAULT not a route hunt")
        raise SystemExit(2)
    route = resolve_route(name)
    steps = disc_db.load_route(route)
    if not steps:
        log("FAULT no saved steps")
        raise SystemExit(2)
    if start < 0 or start > len(steps):
        log("FAULT bad start")
        raise SystemExit(2)
    log(f"ROUTE {name} steps={len(steps)} start={start}")
    room = look()
    room = keep_horse(room)
    room = sell_here(room)
    index = start
    while index < len(steps):
        check_stop()
        room = keep_horse(room)
        ended = hunt_here(room)
        room = keep_horse(room)
        if ended == "unprovoked":
            trio = steps[index : index + 3]
            log(f"retreat unprovoked before {index + 1}")
            for offset, (direction, _note) in enumerate(trio, start=1):
                step_no = index + offset
                log(f"{step_no} {direction} retreat")
                room = step_once(direction)
                room = keep_horse(room)
            index += len(trio)
            room = sell_here(room)
            continue
        room = sell_here(room)
        room = keep_horse(room)
        direction, _note = steps[index]
        index += 1
        log(f"{index} {direction}")
        room = step_once(direction)
        room = keep_horse(room)
    room = sell_here(room)
    room = keep_horse(room)
    hunt_here(room)
    keep_horse(room)
    log("DONE route")
    start_auto_reset()


def remember_hunt(mode: str, arg: str) -> None:
    """Keep the last hunt or route so Repeat can start it again after reset."""
    if mode not in ("hunt", "route") or not arg:
        return
    payload = {"mode": mode, "arg": arg}
    (ROOT / "last-hunt.json").write_text(json.dumps(payload) + "\n", encoding="utf-8")


def auto_reset_wanted() -> bool:
    """True when the Reset tab Auto reset box is ticked."""
    try:
        data = json.loads(RESET_STEPS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(isinstance(data, dict) and data.get("auto_reset"))


def reset_running() -> bool:
    """True when reset.py is already a live command writer."""
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-WindowStyle",
                "Hidden",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'reset\\.py' } | Select-Object -ExpandProperty ProcessId",
            ],
            text=True,
            errors="replace",
            creationflags=0x08000000,
        )
    except (OSError, subprocess.CalledProcessError):
        return False
    return bool(out.strip())


def start_auto_reset() -> None:
    """Start the ticked reset rituals after a route hunt finishes."""
    if not auto_reset_wanted():
        return
    if reset_running():
        log("AUTO RESET already running")
        return
    log("AUTO RESET")
    subprocess.Popen(
        [sys.executable, "-u", str(ROOT / "reset.py")],
        cwd=str(ROOT),
        creationflags=0x00000008 | 0x08000000,
    )


def list_hunts() -> list[dict]:
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT h.name, h.notes, r.name
            FROM dbo.hunt h
            LEFT JOIN dbo.route r ON r.route_id = h.route_id
            ORDER BY h.name
            """
        )
        rows = cur.fetchall()
    found = []
    for name, notes, route in rows:
        steps = disc_db.load_route(route or name)
        first_dir, first_note = (steps[0] if steps else ("", ""))
        found.append(
            {
                "name": name,
                "notes": notes or "",
                "route": route or name,
                "first_dir": first_dir or "",
                "first_note": first_note or "",
            }
        )
    return found


def room_matches(fix: dict, room_text: str, phrases: tuple[str, ...]) -> bool:
    blob = " ".join(
        [
            (fix.get("name") or ""),
            room_text or "",
            (fix.get("room") or ""),
        ]
    ).lower()
    return any(phrase in blob for phrase in phrases)


def infer_start_id(hunt: dict) -> str:
    """Start room id, or empty when the start cannot be identified."""
    if hunt.get("name") in ROUTE_HUNTS:
        return PALACE_LOBBY
    notes = f"{hunt.get('notes') or ''} {hunt.get('first_note') or ''}".lower()
    first_note = hunt.get("first_note") or ""
    first_dir = hunt.get("first_dir") or ""
    named = quow_map.rooms_named_in(first_note)
    if len(named) == 1 and first_dir:
        start = quow_map.room_after_reverse(named[0], first_dir)
        if start:
            return start
    if len(named) == 1:
        return named[0]
    for note_phrases, _room_phrases in KNOWN_STARTS:
        if any(phrase in notes for phrase in note_phrases):
            # Known start is resolved against the live room later.
            return "known:" + note_phrases[0]
    return ""


def hunts_starting_here(fix: dict | None = None, room_text: str = "") -> list[str]:
    fix = fix or current_fix()
    room_text = room_text or (fix.get("room") or "")
    here_id = fix.get("room_id") or ""
    names = []
    for hunt in list_hunts():
        if hunt["name"] not in ROUTE_HUNTS:
            continue
        start = infer_start_id(hunt)
        if here_id:
            if start and start == here_id:
                names.append(hunt["name"])
            continue
        if room_matches(fix, room_text, PALACE_LOBBY_PHRASES):
            names.append(hunt["name"])
    return names


def sto_lat_here(fix: dict, room: str) -> bool:
    if int(fix.get("map_id") or 0) == 39:
        return True
    blob = ((fix.get("map") or "") + " " + (room or "")).lower()
    return "sto-lat" in blob or "sto lat" in blob


def leaves_city(room: str, step: str, sto_lat: bool) -> bool:
    low = h.plain(room).lower()
    place = low
    if sto_lat:
        if step == "east" and "eastern gates" in place and "leading out of the city" in place:
            return True
        if step == "west" and "rimwards gate" in place:
            return True
        if "journey east" in low or "journey west" in low:
            return True
    if "city gate" in place and step in ("east", "west", "north", "south"):
        if "leading out of the city" in place or "gates leading" in place:
            return True
    return False


def off_street(room: str, sto_lat: bool) -> bool:
    if h.in_shop(room):
        return True
    low = h.plain(room).lower()
    opening = low.split(".")[0]
    if sto_lat:
        if any(
            mark in low
            for mark in (
                "sto plains",
                "bleak prospect",
                "plains lie",
                "city walls of sto lat",
                "journey east",
                "journey west",
            )
        ):
            return True
        if re.search(r"\b(?:cabbage fields?|sewers?|hogswatch|fatal rows?)\b", opening):
            return True
        if "royal market" in opening and not re.search(r"\b(?:lane|street|road|alley|way)\b", opening):
            return True
        if "princess island" in low and "this is princess" in low:
            return True
    if h.on_street(room) or h.outdoors(room):
        return False
    return True


def survey_roads(scan: str, room: str) -> list[str]:
    exits = [step for step in printed_exits(room) if step in COMPASS]
    found = []
    low = h.plain(scan).lower()
    for match in re.finditer(r"limit of your vision is ([^.]+?) from here", low):
        words = re.findall(
            r"\b(north|northeast|east|southeast|south|southwest|west|northwest|up|down)\b",
            match.group(1),
        )
        if words and words[0] in exits and words[0] not in found:
            found.append(words[0])
    if found:
        return found
    return exits


def leave_building() -> None:
    room = current_room()
    if not h.in_shop(room) and (h.on_street(room) or h.outdoors(room)):
        return
    exits = printed_exits(room)
    for step in ("out", "backward", "west", "east", "north", "south"):
        if step in exits or (len(exits) == 1 and exits[0] == step):
            log(f"leave {step}")
            step_once(step if step in exits else exits[0])
            return
    if len(exits) == 1:
        log(f"leave {exits[0]}")
        step_once(exits[0])


def handle_ambush() -> None:
    if not h.still_fighting(h.console_tail()):
        return
    log("ambush: drawing")
    draw_both()
    pair = h.hp_pair(h.console()[-5000:])
    if h.below_70(pair):
        log("HP under 70% during ambush, leaving")
        room = current_room()
        exits = printed_exits(room)
        back = BACK.get(h.last_move() if hasattr(h, "last_move") else "", "")
        choices = [back] if back in exits else exits[:1]
        for step in choices:
            if step:
                h.send(step)
    deadline = time.time() + 90
    while h.still_fighting(h.console_tail()) and time.time() < deadline:
        check_stop()
        pair = h.hp_pair(h.console()[-5000:])
        if h.below_70(pair):
            break
        time.sleep(0.4)


def do_survey() -> None:
    draw_both()
    leave_building()
    visited: set[str] = set()
    tried: dict[str, set[str]] = {}
    indoor: dict[str, set[str]] = {}
    edge: dict[tuple[str, str], str] = {}
    scanned: dict[str, list[str]] = {}
    steps_taken = 0
    last_step = ""
    idle_rounds = 0

    def key_of(room: str) -> str:
        fix = current_fix()
        if fix.get("room_id"):
            return str(fix["room_id"])
        return " ".join(h.plain(room).lower().split())[:180]

    while steps_taken < MAX_SURVEY:
        check_stop()
        handle_ambush()
        room = look()
        sto_lat = sto_lat_here(current_fix(), room)
        if off_street(room, sto_lat):
            log("FAULT left the street")
            raise SystemExit(2)
        key = key_of(room)
        visited.add(key)
        scan = h.send("map door text", timeout=12)
        roads = survey_roads(scan, room)
        if sto_lat:
            kept = []
            for step in roads:
                if leaves_city(room, step, True):
                    log(f"refuse gate {step}")
                    tried.setdefault(key, set()).add(step)
                    indoor.setdefault(key, set()).add(step)
                    continue
                kept.append(step)
            roads = kept
        scanned[key] = roads
        log(f"at {key} roads {roads or 'none'}")
        done = tried.get(key, set()) | indoor.get(key, set())
        choices = [step for step in roads if step not in done]
        choices.sort(key=lambda step: DIR_ORDER.index(step) if step in DIR_ORDER else 99)
        if last_step:
            reverse = BACK.get(last_step, "")
            forward = [step for step in choices if step != reverse]
            if forward:
                choices = forward
        if choices:
            idle_rounds = 0
            step = choices[0]
            peek = h.send("look " + step)
            if blocked(peek) or off_street(peek, sto_lat) or leaves_city(room, step, sto_lat):
                log(f"refuse {step}")
                indoor.setdefault(key, set()).add(step)
                tried.setdefault(key, set()).add(step)
                continue
            before = key
            step_once(step)
            steps_taken += 1
            last_step = step
            after_room = current_room()
            after = key_of(after_room)
            if off_street(after_room, sto_lat):
                log(f"left street by {step}; stepping back")
                indoor.setdefault(before, set()).add(step)
                tried.setdefault(before, set()).add(step)
                back = BACK.get(step, "")
                if back:
                    h.send(back)
                    steps_taken += 1
                    last_step = back
                continue
            edge[(before, step)] = after
            tried.setdefault(before, set()).add(step)
            continue
        # Walk toward a visited room that still has an untried road.
        queue = deque([(key, [])])
        seen = {key}
        path = []
        while queue:
            place, sofar = queue.popleft()
            if place != key and place in visited:
                pending = [
                    step
                    for step in scanned.get(place, [])
                    if step not in tried.get(place, set()) and step not in indoor.get(place, set())
                ]
                if pending:
                    path = sofar
                    break
            for (src, step), dest in list(edge.items()):
                if src != place or dest in seen:
                    continue
                if step in indoor.get(place, set()):
                    continue
                seen.add(dest)
                queue.append((dest, sofar + [step]))
        if not path:
            idle_rounds += 1
            if idle_rounds >= 2:
                break
            continue
        idle_rounds = 0
        step = path[0]
        step_once(step)
        steps_taken += 1
        last_step = step
    log(f"surveyed rooms: {len(visited)}")
    log("DONE survey")


def main() -> None:
    if STOPFILE.exists():
        STOPFILE.unlink()
    LOG.write_text("", encoding="utf-8")
    PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
    mode = (sys.argv[1] if len(sys.argv) > 1 else "").strip().lower()
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    start = 0
    if mode == "route" and len(sys.argv) > 3 and sys.argv[3].isdigit():
        start = int(sys.argv[3])
    log(f"MAPGO {mode} {arg}".strip())
    remember_hunt(mode, arg)
    ritual_stall.begin(mode or "walk")
    try:
        if mode == "speedwalk":
            do_speedwalk(arg)
        elif mode == "hunt":
            do_hunt(arg)
        elif mode == "route":
            do_route(arg, start)
        elif mode == "survey":
            do_survey()
        else:
            log("FAULT unknown mode")
            raise SystemExit(2)
        ritual_stall.finish("DONE " + (mode or "walk"))
    except Exception:
        import traceback

        detail = traceback.format_exc()
        log("FAULT crash")
        with LOG.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(detail)
        raise
    finally:
        if PIDFILE.exists():
            try:
                PIDFILE.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    main()
