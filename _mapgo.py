"""Walkers started from the spectator full-screen map.

Speedwalk sets alias spw and sends it. Hunt walks that path and fights
intervening rooms. Route hunt walks a saved hunt. Survey maps streets
with map door text. This script sends Discworld commands.
"""
from __future__ import annotations

import os
import re
import sys
import time
from collections import deque
from pathlib import Path

import daftjunk_minimap
import disc_db
import hunt_loop as h
import quow_map

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "mapgo.log"
PIDFILE = ROOT / "mapgo.pid"
STOPFILE = ROOT / "mapgo.stop"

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
    fix = daftjunk_minimap.locate(console_text())
    if not fix.get("room_id"):
        fix = daftjunk_minimap.locate(console_text())
    return fix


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
    raw = console_text()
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
    for extra in ("backward", "out", "in"):
        if re.search(rf"\b{extra}\b", blob) and extra not in found:
            found.append(extra)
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
    if direction not in exits and direction not in ("backward", "out"):
        log(f"FAULT {direction} not in {exits}")
        raise SystemExit(2)
    if swim_only(direction, room):
        log(f"FAULT {direction} is only a swim exit")
        raise SystemExit(2)
    chunk = h.send(direction)
    if blocked(chunk) and "obvious exit" not in h.plain(chunk).lower():
        log(f"FAULT blocked {direction}")
        raise SystemExit(2)
    return current_room()


def draw_both() -> None:
    if not h.club_held() and not h.club_missing():
        h.draw_club_left()
    if not h.sabre_held():
        h.send("draw sabre")
    log("drew club and sabre")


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


def wait_alias(dest_id: str, steps: int) -> None:
    deadline = time.time() + max(30, steps * 4)
    while time.time() < deadline:
        check_stop()
        fix = current_fix()
        if fix.get("room_id") == dest_id:
            return
        time.sleep(0.3)
    log("FAULT speedwalk did not arrive")
    raise SystemExit(2)


def do_speedwalk(dest_id: str) -> None:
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
    fix = current_fix()
    here_id = fix.get("room_id") or ""
    path = quow_map.shortest_path(here_id, dest_id) if here_id else None
    if path is None:
        log("FAULT no path")
        raise SystemExit(2)
    dest = quow_map.place_of(dest_id) or {}
    dest_name = dest.get("name") or dest_id
    log(f"HUNT {dest_name} steps={len(path)}")
    room = look()
    if here_id != dest_id:
        hunt_here(room)
    step_no = 0
    guard = 0
    last = ""
    recent: list[str] = []
    while here_id != dest_id and guard < 400:
        guard += 1
        check_stop()
        room = look()
        direction, _remain = hunt_choice(here_id, dest_id, room, last)
        if not direction:
            log(f"FAULT no printed path {printed_exits(room)}")
            raise SystemExit(2)
        step_no += 1
        log(f"{step_no} {direction}")
        step_once(direction)
        nxt = quow_neighbour(here_id, direction)
        room = look()
        block = daftjunk_minimap.room_block(console_text())
        placed = current_fix().get("room_id") or ""
        printed = quow_map.printed_exits(block) if block else set()
        # A seen street can make street_fits reject the room we just walked
        # into. Keep that walked neighbour when every printed exit is one
        # Quow recorded for it.
        walked_ok = bool(nxt and printed and printed <= quow_map.compass_exits(nxt))
        if nxt and block and (quow_map.follow_fits(nxt, block) or walked_ok):
            here_id = nxt
        elif placed:
            here_id = placed
        elif nxt:
            here_id = nxt
        else:
            log("FAULT lost placement")
            raise SystemExit(2)
        last = direction
        recent.append(here_id)
        if _hunt_looping(recent):
            log("FAULT loop")
            raise SystemExit(2)
        room = look()
        if here_id != dest_id:
            ended = hunt_here(room)
            if ended == "unprovoked":
                log("unprovoked")
    if here_id != dest_id:
        log("FAULT hunt did not arrive")
        raise SystemExit(2)
    log("DONE hunt")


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
    index = start
    while index < len(steps):
        check_stop()
        ended = hunt_here(room)
        if ended == "unprovoked":
            trio = steps[index : index + 3]
            log(f"retreat unprovoked before {index + 1}")
            for offset, (direction, _note) in enumerate(trio, start=1):
                step_no = index + offset
                log(f"{step_no} {direction} retreat")
                room = step_once(direction)
                if "obvious exit" not in h.plain(room).lower():
                    room = look()
            index += len(trio)
            continue
        direction, _note = steps[index]
        index += 1
        log(f"{index} {direction}")
        room = step_once(direction)
        if "obvious exit" not in h.plain(room).lower():
            room = look()
    hunt_here(room)
    log("DONE route")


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
    finally:
        if PIDFILE.exists():
            try:
                PIDFILE.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    main()
