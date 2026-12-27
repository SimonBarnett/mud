"""Survey safe Sto Lat streets from the blue general store. No planned fights."""
import os
import re
import time
from collections import deque
from pathlib import Path

import area_locations as locations
import hunt_loop as h
import _qfil as q

LOG = Path(r"C:\mud\stolat-survey.log")
PIDFILE = Path(r"C:\mud\stolat-survey.pid")
q.RUNLOG = LOG

STORE_MARK = "rather blue store"
MAX_STEPS = 2500
TAIL = 200000
LOOK_DIR = re.compile(
    r">> 'look (?:north|northeast|east|southeast|south|southwest|west|northwest)'"
)

visited: set[str] = set()
tried: dict[str, set[str]] = {}
indoor: dict[str, set[str]] = {}
edge: dict[tuple[str, str], str] = {}
notes: dict[str, str] = {}
steps_taken = 0
last_step = ""
arrived = False
_tail = {"size": -1, "text": ""}


def log(text: str) -> None:
    print(text, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")


def plain_tail(limit: int = TAIL) -> str:
    """Strip only the recent console. The full log is too large to rescan."""
    raw = h.console()
    size = len(raw)
    if size != _tail["size"]:
        chunk = raw[-TAIL:]
        cut = chunk.find("\n")
        if cut >= 0:
            chunk = chunk[cut + 1 :]
        text = h.plain(chunk)
        _tail["text"] = re.sub(r"(?:\d{1,3};)+\d{1,3}m", "", text)
        _tail["size"] = size
    text = _tail["text"]
    if limit < len(text):
        cut = text.find("\n", len(text) - limit)
        return text[cut + 1 :] if cut >= 0 else text[-limit:]
    return text


def recent_text() -> str:
    """Current room context without reparsing the whole console."""
    return plain_tail()[-24000:]


def here_room() -> str:
    """Current room, ignoring a look through an exit."""
    text = plain_tail()
    low = text.lower()
    pos = len(text)
    while True:
        at = low.rfind("obvious exit", 0, pos)
        if at < 0:
            return h.latest_room(text)
        start = text.rfind(">> ", 0, at)
        head = text[start : start + 48] if start >= 0 else ""
        if LOOK_DIR.match(head):
            pos = start if start >= 0 else at
            continue
        block = text[start if start >= 0 else max(0, at - 2500) :]
        nxt = block.find("\n>> ", 1)
        return block if nxt < 0 else block[:nxt]


def here_key(text: str = "") -> str:
    return q.stable_place(text or here_room() or recent_text())


def reply_body(after: str) -> str:
    """Drop the queued-command line and the prompt that follows it."""
    low = after.lower()
    at = low.find("queued command")
    if at < 0:
        return after
    rest = after[at:]
    prompt = re.search(r"(?m)^>", rest)
    if not prompt:
        return ""
    return rest[prompt.end() :]


def command_done(cmd: str, after: str) -> bool:
    body = reply_body(after)
    low = body.lower()
    if not low.strip():
        return False
    failed = any(
        bad in low
        for bad in (
            "doesn't work", "try something else", "locked",
            "what?", "can't go", "cannot go", "cannot find",
        )
    )
    if cmd in h.DIRS:
        return "obvious exit" in low or failed
    if cmd == "look" or cmd.startswith("look "):
        return "obvious exit" in low or failed or "dark here" in low
    if cmd == "map door text":
        return "limit of your vision" in low or failed
    return re.search(r"(?m)^>", after) is not None


def send(cmd: str, timeout: float = 12) -> str:
    """Send one command and wait until its own reply has arrived."""
    if h.is_room_look(cmd) and real_ambush():
        log("  skip look during combat")
        return ""
    mark = len(h.console())
    with h.CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    echo = ">> " + repr(cmd)
    deadline = time.time() + timeout
    after = ""
    while time.time() < deadline:
        raw = h.console()
        if len(raw) > mark:
            text = re.sub(r"(?:\d{1,3};)+\d{1,3}m", "", h.plain(raw[mark:]))
            if echo in text:
                after = text.split(echo, 1)[1]
                if command_done(cmd, after):
                    quiet_until = time.time() + 0.12
                    last = len(h.console())
                    while time.time() < quiet_until:
                        time.sleep(0.03)
                        now = len(h.console())
                        if now != last:
                            last = now
                            quiet_until = time.time() + 0.12
                    raw = h.console()
                    text = re.sub(r"(?:\d{1,3};)+\d{1,3}m", "", h.plain(raw[mark:]))
                    return text.split(echo, 1)[1] if echo in text else after
        time.sleep(0.03)
    raw = h.console()
    text = re.sub(r"(?:\d{1,3};)+\d{1,3}m", "", h.plain(raw[mark:]))
    at = text.rfind(echo)
    return text[at + len(echo) :] if at >= 0 else after


def off_safe_street(chunk: str) -> bool:
    place = q.place_text(chunk)
    street_here = q.area_street(chunk)
    flat = q.flat(chunk).lower()
    return (
        q.bad_room(place, street_here)
        or h.in_shop(chunk)
        or not street_here
        or "sto plains" in place
        or "bleak prospect" in place
        or "plains lie" in place
        or "city walls of sto lat" in place
        or "journey east" in flat
        or "journey west" in flat
        or forbidden_room(chunk)
    )


def in_store(text: str = "") -> bool:
    room = text or here_room()
    return STORE_MARK in q.flat(room).lower()


def compass_exits(text: str) -> list[str]:
    return [step for step in q.exits_in(text) if step in q.VEC]


def mark_tried(place: str, step: str) -> None:
    tried.setdefault(place, set()).add(step)


def safe_roads(scan: str, room: str) -> list[str]:
    exits = compass_exits(room)
    roads = q.road_dirs(scan, exits) if scan else []
    if not roads:
        roads = exits
    kept = []
    for step in roads:
        if step not in exits:
            continue
        if refused_exit(room, step):
            log(f"  refuse gate {step}")
            mark_tried(here_key(room), step)
            indoor.setdefault(here_key(room), set()).add(step)
            continue
        kept.append(step)
    return kept


def record_text(room: str) -> str:
    """Console tail ending at the current room, so a peek is not recorded."""
    text = plain_tail()
    marker = (room or "").strip()[:60]
    at = text.rfind(marker) if marker else -1
    if at >= 0:
        text = text[: at + len(room)]
    return text[-80000:]


def record_here(text: str, step: str = "") -> str:
    room = text or here_room()
    locations.record_current(record_text(room), step)
    key = here_key(room)
    visited.add(key)
    notes[key] = q.flat(q.place_text(room))[:160]
    return key


def leaves_city_gate(room: str, step: str) -> bool:
    """True when this step walks out through a Sto Lat gate."""
    place = q.place_text(room)
    if step == "east" and "eastern gates" in place and "leading out of the city" in place:
        return True
    if step == "west" and "rimwards gate" in place:
        return True
    return False


def refused_exit(room: str, step: str) -> bool:
    """True when this step leaves Sto Lat or a safe street."""
    return (
        q.leaves_sto_lat(room, step)
        or q.toward_city_gate(room, step)
        or leaves_city_gate(room, step)
    )


def outside_city(text: str) -> bool:
    """True when this room is beyond a Sto Lat gate."""
    flat = q.flat(text).lower()
    place = q.place_text(text)
    return (
        "journey east" in flat
        or "journey west" in flat
        or "plains lie" in place
        or "city walls of sto lat" in place
        or "sto plains" in place
    )


def forbidden_room(text: str) -> bool:
    place = q.flat(q.place_text(text)).lower()
    opening = place.split(".")[0]
    streetish = re.search(r"\b(?:lane|street|road|alley|way)\b", opening)
    if "royal market" in opening and not streetish:
        return True
    if "rimwards gate" in opening and not streetish:
        return True
    if re.search(r"\b(?:cabbage fields?|sewers?|hogswatch|fatal rows?)\b", opening):
        return True
    return False


def person_present(text: str) -> bool:
    return bool(h.beings(text))


def sheathe_if_clear() -> None:
    room = here_room()
    if person_present(room) or in_store(room):
        return
    if h.club_held() or h.sabre_held():
        send("sh")


def real_ambush() -> bool:
    """True only when damage or an attack actually landed on us."""
    tail = plain_tail()[-8000:].lower()
    if not h.still_fighting(plain_tail()[-160000:]) and "attacks you" not in tail:
        if "hp:" not in tail[-2000:] and not h.DAMAGE_TO_US.search(tail[-2000:]):
            return False
    mark = max(tail.rfind(">> 'look'"), tail.rfind(">> 'l'"), tail.rfind(">> 'sh'"))
    after = tail[mark:] if mark >= 0 else tail
    return (
        "hp:" in after
        or "attacks you" in after
        or bool(h.DAMAGE_TO_US.search(after))
    )


def handle_combat() -> None:
    if not real_ambush():
        return
    if in_store():
        log("FAULT combat flagged inside the store")
        raise SystemExit(6)
    log("  ambush: drawing and handling the fight")
    q.draw_now()
    if q.hp_low():
        log("  HP under 70% during ambush, leaving")
        q.retreat_three()
    deadline = time.time() + 90
    while real_ambush() and time.time() < deadline:
        if q.hp_low():
            log("  HP under 70% during ambush, leaving")
            q.retreat_three()
            break
        time.sleep(0.4)
    if real_ambush():
        log("FAULT still fighting after ambush")
        raise SystemExit(6)
    room = send("look") or here_room()
    if q.hp_low():
        log("FAULT low health after ambush")
        raise SystemExit(6)
    sheathe_if_clear()
    log(f"  ambush ended: {q.flat(room)[-80:]}")


def peek_ok(step: str) -> bool:
    peek = send("look " + step)
    low = q.flat(peek).lower()
    if "cannot find" in low or "closed" in low or "what?" in low:
        return False
    if q.dark_room(peek):
        return True
    if "obvious exit" not in low:
        return True
    if off_safe_street(peek):
        return False
    return True


def walk(step: str) -> str:
    global last_step, steps_taken, arrived
    handle_combat()
    if real_ambush():
        log("FAULT combat before move")
        raise SystemExit(6)
    before = here_key()
    chunk = send(step)
    steps_taken += 1
    last_step = step
    q.last_step = step
    arrived = False
    if "obvious exit" not in q.flat(chunk).lower():
        log(f"  move {step} failed: {q.flat(chunk)[-160:]}")
        mark_tried(before, step)
        return ""
    if q.dark_room(chunk):
        chunk = q.light_if_dark(chunk, step)
    if in_store(chunk):
        record_here(chunk, step)
        edge[(before, step)] = here_key(chunk)
        log(f"  entered store by {step}")
        arrived = True
        return here_key(chunk)
    if off_safe_street(chunk):
        log(f"  left safe street by {step}; stepping back")
        indoor.setdefault(before, set()).add(step)
        mark_tried(before, step)
        edge.pop((before, step), None)
        back = q.BACK.get(step, "")
        if back:
            returned = send(back)
            steps_taken += 1
            last_step = back
            q.last_step = back
            if "obvious exit" in q.flat(returned).lower():
                record_here(returned, back)
                arrived = True
        if off_safe_street(here_room()) and not in_store():
            log("FAULT still off the street")
            raise SystemExit(5)
        return ""
    key = record_here(chunk, step)
    edge[(before, step)] = key
    back = q.BACK.get(step)
    if back and back in compass_exits(chunk):
        edge.setdefault((key, back), before)
    mark_tried(before, step)
    log(f"  move {step}: {notes.get(key, key)[:100]}")
    arrived = True
    handle_combat()
    return key


def scan_here() -> tuple[str, str, list[str]]:
    global arrived
    handle_combat()
    room = here_room() if arrived else (send("look") or here_room())
    if q.dark_room(room):
        room = q.light_if_dark(room)
    if in_store(room):
        key = record_here(room)
        arrived = False
        return key, room, []
    scan = send("map door text", timeout=12)
    room = here_room() or room
    key = record_here(room)
    roads = safe_roads(scan, room)
    q.remember_roads(scan, room)
    arrived = True
    log(f"  at {notes.get(key, key)[:90]}")
    log(f"  roads: {roads or 'none'}")
    return key, room, roads


def untried_roads(key: str, roads: list[str]) -> list[str]:
    done = tried.get(key, set()) | indoor.get(key, set())
    fresh = []
    for step in roads:
        if step in done:
            continue
        fresh.append(step)
    fresh.sort(key=lambda step: q.DIR_ORDER.index(step) if step in q.DIR_ORDER else 99)
    # Prefer a road whose destination is still unknown or unvisited.
    fresh.sort(key=lambda step: 0 if edge.get((key, step)) not in visited else 1)
    return fresh


def room_has_gap(key: str) -> bool:
    # A visited room still needs a walk if a recorded outdoor edge is missing
    # and the exit was never classified. Live roads are checked on arrival.
    return False


def path_to_gap() -> list[str]:
    """Shortest recorded walk to a visited room that still has an untried road."""
    start = here_key()
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        place, path = queue.popleft()
        if place != start and place in visited:
            # Gap rooms are those we have stood in and left an outdoor exit untried.
            pending = [
                step for step in tried.get(place, set())
            ]
            known = set(tried.get(place, set())) | set(indoor.get(place, set()))
            exits = []
            # Reconstruct candidate exits from recorded edges and notes.
            for (src, step), dest in edge.items():
                if src == place:
                    exits.append(step)
            # If every recorded edge from here was walked, this room is done
            # unless we never scanned it. Scanned rooms store tried exits.
            if place in scanned and any(step not in known for step in scanned[place]):
                return path
        for (src, step), dest in list(edge.items()):
            if src != place or dest in seen:
                continue
            seen.add(dest)
            queue.append((dest, path + [step]))
    return []


scanned: dict[str, list[str]] = {}


def nearest_gap_path() -> list[str]:
    start = here_key()
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        place, path = queue.popleft()
        if place != start and place in visited:
            if place not in scanned:
                return path
            if untried_roads(place, scanned.get(place) or []):
                return path
        for (src, step), dest in list(edge.items()):
            if src != place or dest in seen:
                continue
            if step in indoor.get(place, set()):
                continue
            if dest not in visited:
                continue
            seen.add(dest)
            queue.append((dest, path + [step]))
    return []


def path_to_store_street() -> list[str]:
    start = here_key()
    goals = {
        dest
        for (src, step), dest in edge.items()
        if step == "west" and STORE_MARK in notes.get(src, "")
    }
    # The street room outside the store is the one whose east exit enters the store.
    goals |= {
        src
        for (src, step), dest in edge.items()
        if step == "east" and STORE_MARK in notes.get(dest, "")
    }
    if start in goals:
        return []
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        place, path = queue.popleft()
        for (src, step), dest in list(edge.items()):
            if src != place or dest in seen:
                continue
            if step in indoor.get(place, set()):
                continue
            seen.add(dest)
            nxt = path + [step]
            if dest in goals:
                return nxt
            queue.append((dest, nxt))
    return []


def leave_store() -> None:
    room = send("look")
    if not in_store(room):
        global arrived
        log("  already outside the store")
        record_here(room)
        sheathe_if_clear()
        arrived = True
        return
    record_here(room)
    log("  leaving the store west")
    if not walk("west"):
        log("FAULT could not leave the store")
        raise SystemExit(2)
    sheathe_if_clear()


def return_to_store() -> None:
    if in_store():
        log("  already in the store")
        return
    path = path_to_store_street()
    room = send("look") or here_room()
    if not path and "east" not in compass_exits(room):
        log("FAULT no recorded path back to the store street")
        raise SystemExit(7)
    log(f"  return path: {' '.join(path) or 'already outside'}")
    for step in path:
        if steps_taken >= MAX_STEPS:
            log("FAULT survey step limit before return")
            raise SystemExit(7)
        if not walk(step):
            log("FAULT return step failed")
            raise SystemExit(7)
    room = here_room()
    if "east" not in compass_exits(room):
        room = send("look")
    if "east" not in compass_exits(room):
        log("FAULT store east exit missing")
        raise SystemExit(7)
    walk("east")
    if not in_store():
        log("FAULT did not return to the store")
        raise SystemExit(7)
    log("  back in the store")


def seed_from_console() -> None:
    rooms = locations.rooms_with_street(plain_tail())
    previous = ""
    previous_text = ""
    for cmd, room in rooms[-400:]:
        text = room.get("text") or ""
        if outside_city(text):
            if previous and cmd in q.VEC:
                indoor.setdefault(previous, set()).add(cmd)
                mark_tried(previous, cmd)
                edge.pop((previous, cmd), None)
            previous = ""
            previous_text = ""
            continue
        key = q.stable_place_from(room)
        visited.add(key)
        if previous and cmd in q.VEC:
            if refused_exit(previous_text, cmd):
                indoor.setdefault(previous, set()).add(cmd)
                mark_tried(previous, cmd)
            else:
                edge[(previous, cmd)] = key
                mark_tried(previous, cmd)
                back = q.BACK.get(cmd)
                if back:
                    edge.setdefault((key, back), previous)
        previous = key
        previous_text = text


def main() -> None:
    LOG.write_text("", encoding="utf-8")
    PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
    log("STOLAT SURVEY")
    q.plain = plain_tail
    seed_from_console()
    leave_store()
    idle_rounds = 0
    last_scan = ""
    while steps_taken < MAX_STEPS:
        key_now = here_key()
        if arrived and key_now == last_scan and key_now in scanned:
            key, room, roads = key_now, here_room(), scanned[key_now]
        else:
            key, room, roads = scan_here()
            last_scan = key
        scanned[key] = roads
        choices = untried_roads(key, roads)
        if choices:
            idle_rounds = 0
            step = choices[0]
            dest = edge.get((key, step))
            if dest is None and step not in indoor.get(key, set()):
                if not peek_ok(step):
                    log(f"  refuse {step}: not a safe street")
                    indoor.setdefault(key, set()).add(step)
                    mark_tried(key, step)
                    continue
            log(f"  survey {step}")
            walk(step)
            continue
        path = nearest_gap_path()
        if not path:
            idle_rounds += 1
            if idle_rounds >= 2:
                break
            continue
        idle_rounds = 0
        step = path[0]
        room_now = here_room()
        if step in indoor.get(key_now, set()) or refused_exit(room_now, step):
            log(f"  refuse gap {step}")
            indoor.setdefault(key_now, set()).add(step)
            mark_tried(key_now, step)
            edge.pop((key_now, step), None)
            continue
        log(f"  toward gap: {' '.join(path)}")
        walk(step)
    else:
        log("FAULT survey step limit")
        raise SystemExit(7)
    log(f"  surveyed rooms: {len(visited)}")
    return_to_store()
    log("DONE")


if __name__ == "__main__":
    main()
