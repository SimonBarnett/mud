"""Stop a hunt when the blood bay horse wanders off, recover him, then continue.

Detection reads console text. Recovery sends Discworld commands.
"""
from __future__ import annotations

import re
import time

import hunt_loop as h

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
COMPASS = tuple(BACK)
LEAVE_RE = re.compile(
    r"blood bay horse leaves (north|northeast|east|southeast|south|southwest|west|northwest|up|down)\b",
    re.I,
)
FOLLOW_MARKS = (
    "starts to follow you",
    "begins to follow you",
    "succeeds in following you",
    "already following you",
)
SEARCH_DEPTH = 3
SEARCH_STEPS = 48
LEAD_TRIES = 6
OCARINA_PLAYS = 4
OCARINA_WAIT = 12


def _plain(text: str) -> str:
    # Only the current room and the lines just around it. The full console is
    # tens of megabytes, and stripping it made an empty room take half a minute.
    text = text or ""
    if len(text) > 8000:
        text = text[-8000:]
    return h.plain(text)


def horse_in(text: str) -> bool:
    """True when a live blood bay horse is named. A ghost does not count."""
    low = " ".join(_plain(text).lower().split()).replace("ghost of a blood bay horse", "")
    return "blood bay horse" in low


def horse_standing(text: str) -> bool:
    """True when the latest room listing still shows the horse standing here."""
    plain = _plain(text)
    low = plain.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return False
    blob = plain[at:]
    cut = blob.find(">>")
    if cut >= 0:
        blob = blob[:cut]
    # The shop look wraps "blood bay" and "horse" onto two lines. A raw
    # substring miss treated the horse standing here as lost.
    blob_low = " ".join(blob.lower().split()).replace("ghost of a blood bay horse", "")
    if "blood bay horse" not in blob_low:
        return False
    lost = max(blob_low.rfind("wanders off"), blob_low.rfind("blood bay horse leaves"))
    seen = max(
        blob_low.rfind("standing here"),
        blob_low.rfind("succeeds in following"),
        blob_low.rfind("blood bay horse arrives"),
    )
    if lost >= 0 and lost > seen:
        return False
    return seen >= 0 or "standing" in blob_low


def _horse_line(line: str) -> bool:
    low = line.lower()
    return "blood bay horse" in low or "forgotten about the blood bay horse" in low


def _plain_events(text: str) -> str:
    """Horse events from more than the current room. A fight can push the wander off an 8000-character tail."""
    text = text or ""
    if len(text) > 160000:
        text = text[-160000:]
    return h.plain(text)


def last_horse_event(text: str) -> str:
    """Last follow, loss, or presence event for Barleyfold's horse."""
    event = ""
    for line in _plain_events(text).splitlines():
        if not _horse_line(line):
            continue
        low = line.lower()
        if "ghost of a blood bay horse" in low:
            continue
        if any(mark in low for mark in FOLLOW_MARKS):
            event = "follow"
        elif "wanders off" in low or "forgotten about the blood bay horse" in low:
            event = "lost"
        elif "blood bay horse leaves " in low:
            event = "lost"
    return event


def horse_lost(text: str) -> bool:
    """True when the latest horse event is a wander, leave, or forgotten line."""
    return last_horse_event(text) == "lost"


def horse_stabled(text: str) -> bool:
    """True when the horse was handed to the stablehands and has not come back out."""
    plain = _plain(text).lower()
    stabled = max(
        plain.rfind("hand the blood bay horse over to the stablehands"),
        plain.rfind("handed the blood bay horse over to the stablehands"),
    )
    if stabled < 0:
        return False
    # The cabbage also "succeeds in following". Only a horse follow means he left the stable.
    returned = max(
        plain.rfind("blood bay horse succeeds in following"),
        plain.rfind("blood bay horse and a cabbage succeed in following"),
        plain.rfind("blood bay horse is already following"),
        plain.rfind("blood bay horse starts to follow"),
        plain.rfind("blood bay horse begins to follow"),
        plain.rfind("bring a blood bay horse"),
        plain.rfind("destable my"),
        plain.rfind("destable dobin"),
    )
    return stabled > returned


def leave_dir(text: str) -> str:
    """Direction of the latest blood bay horse departure, or empty."""
    found = ""
    for line in _plain_events(text).splitlines():
        match = LEAVE_RE.search(line)
        if match and "ghost of a blood bay horse" not in line.lower():
            found = match.group(1).lower()
    return found


def with_horse(room: str, text: str) -> bool:
    """True when the horse is here or the latest event says he is following."""
    if horse_lost(text) and not horse_in(room):
        return False
    if horse_in(room):
        return True
    return last_horse_event(text) == "follow"


def _after_echo(text: str, echo: str) -> str:
    plain = h.plain(text or "")
    at = plain.lower().rfind(echo)
    return plain[at:] if at >= 0 else ""


def _ocarina_got(text: str) -> bool:
    low = " ".join(_plain(text).lower().split())
    return "you get" in low and "ocarina" in low


def _ocarina_held(text: str) -> bool:
    low = " ".join(_plain(text).lower().split())
    return "ocarina" in low and (
        "you hold" in low or "already holding" in low or "holding the cracked ocarina" in low
    )


def take_ocarina() -> bool:
    """Get the cracked ocarina from the satchel, or keep it if it is already out."""
    chunk = h.send("get ocarina from sa", timeout=20)
    if _ocarina_got(chunk):
        return True
    # The ocarina belongs in sa. If it was left in bp, take it from there.
    chunk = h.send("get ocarina from bp", timeout=20)
    if _ocarina_got(chunk):
        return True
    low = _plain(chunk).lower()
    if "cannot find" not in low:
        return "ocarina" in low
    # Already carried or held: get from sa fails, hold still works.
    held = h.send("hold ocarina", timeout=20)
    return _ocarina_held(held)


def hold_ocarina() -> bool:
    """Hold the ocarina in both hands. Sheathe first if the hands are full."""
    chunk = h.send("hold ocarina", timeout=20)
    if _ocarina_held(chunk):
        return True
    low = _plain(chunk).lower()
    if "cannot find" in low:
        return False
    h.sheathe_sabres()
    chunk = h.send("hold ocarina", timeout=20)
    return _ocarina_held(chunk)


def stow_ocarina() -> None:
    """Put the ocarina back in the satchel. Pick it up first if it was dropped."""
    chunk = _plain(h.send("pis ocarina", timeout=20)).lower()
    if "you put" in chunk and "ocarina" in chunk:
        return
    if "cannot find" not in chunk:
        return
    got = h.send("get ocarina", timeout=15)
    if _ocarina_got(got):
        h.send("pis ocarina", timeout=20)


def horse_came(text: str) -> bool:
    """True when the summoned horse has arrived in the recent text."""
    low = " ".join(_plain(text).lower().split()).replace("ghost of a blood bay horse", "")
    return "blood bay horse gallops in" in low or "blood bay horse arrives" in low


def wait_for_horse(check_stop, room_now) -> bool:
    """Wait for the horse after play ocarina. Arrival can follow the prompt."""
    deadline = time.time() + OCARINA_WAIT
    while time.time() < deadline:
        check_stop()
        after = _after_echo(h.console_tail(), ">> 'play ocarina'")
        if horse_came(after):
            room = room_now()
            return horse_standing(room) or horse_in(room)
        time.sleep(0.4)
    room = room_now()
    return horse_standing(room) or horse_in(room)


def prepare_ocarina(log, check_stop) -> bool:
    """Get the ocarina from the satchel and hold it."""
    check_stop()
    if not take_ocarina():
        log("HORSE ocarina missing")
        return False
    if not hold_ocarina():
        log("HORSE ocarina not held")
        return False
    log("HORSE ocarina")
    return True


def play_here(log, check_stop, room_now) -> bool:
    """Play the ocarina in this room. True when the horse is here afterward."""
    for _ in range(OCARINA_PLAYS):
        check_stop()
        room = room_now()
        # Arrival text can still name a horse who has already wandered off.
        if last_horse_event(h.console_tail()) != "lost" and (
            horse_standing(room) or horse_in(room)
        ):
            return True
        if not hold_ocarina():
            log("HORSE ocarina not held")
            return False
        played = _plain(h.send("play ocarina", timeout=25)).lower()
        if "need to be holding" in played:
            continue
        if "too tired" in played:
            log("HORSE ocarina tired")
            h.wait_for_gp(80)
            continue
        log("HORSE play")
        if horse_came(played):
            room = room_now()
            if horse_standing(room) or horse_in(room):
                log("HORSE summoned")
                return True
        if wait_for_horse(check_stop, room_now):
            log("HORSE summoned")
            return True
        return False
    return False


def _lead() -> bool:
    for _ in range(LEAD_TRIES):
        chunk = _plain(h.send("lead dobin", timeout=20)).lower()
        if any(mark in chunk for mark in FOLLOW_MARKS):
            return True
        if "cannot find" in chunk and "blood bay horse" in chunk:
            return False
        if "don't feel up to leading" in chunk or "do not feel up to leading" in chunk:
            time.sleep(10)
            continue
        time.sleep(2)
    return False


def _look_dir(direction: str) -> str:
    return _plain(h.send("look " + direction, timeout=20))


def _closed(text: str) -> bool:
    low = text.lower()
    return "closed" in low and "blood bay horse" not in low


def _shopish(text: str) -> bool:
    low = text.lower()
    if horse_in(text):
        return False
    return "only obvious exit" in low or "shopkeeper" in low


class _Search:
    def __init__(self, log, check_stop, room_now, exits_of):
        self.log = log
        self.check_stop = check_stop
        self.room_now = room_now
        self.exits_of = exits_of
        self.steps = 0
        self.trail: list[str] = []

    def step(self, direction: str) -> bool:
        self.check_stop()
        if self.steps >= SEARCH_STEPS:
            return False
        chunk = _plain(h.send(direction, timeout=20))
        self.steps += 1
        low = chunk.lower()
        if "obvious exit" not in low:
            return False
        self.trail.append(direction)
        self.log("HORSE search " + direction)
        return True

    def back(self) -> None:
        if not self.trail:
            return
        direction = BACK[self.trail[-1]]
        self.check_stop()
        chunk = _plain(h.send(direction, timeout=20))
        self.steps += 1
        if "obvious exit" not in chunk.lower():
            self.log("FAULT lost horse")
            raise SystemExit(2)
        self.trail.pop()

    def ordered_exits(self, room: str, prefer: str) -> list[str]:
        exits = [step for step in self.exits_of(room) if step in BACK]
        if prefer in exits:
            return [prefer] + [step for step in exits if step != prefer]
        return exits

    def find(self, depth: int, prefer: str) -> bool:
        self.check_stop()
        room = self.room_now()
        if horse_in(room):
            return True
        if depth <= 0 or self.steps >= SEARCH_STEPS:
            return False
        exits = self.ordered_exits(room, prefer)
        for direction in exits:
            seen = _look_dir(direction)
            # A directional look prints the far room. Refresh the room we are in.
            self.room_now()
            if _closed(seen) or _shopish(seen):
                continue
            if horse_in(seen):
                return self.step(direction) and horse_standing(self.room_now())
        for direction in exits:
            seen = _look_dir(direction)
            self.room_now()
            if _closed(seen) or _shopish(seen):
                continue
            if not self.step(direction):
                continue
            if self.find(depth - 1, ""):
                return True
            self.back()
        return False

    def find_playing(self, depth: int, prefer: str, play) -> bool:
        """Walk rooms and play the ocarina in each one until the horse is found."""
        self.check_stop()
        room = self.room_now()
        # A lost horse can still be named in a stale arrival listing.
        if last_horse_event(h.console_tail()) != "lost" and (
            horse_standing(room) or horse_in(room)
        ):
            return True
        if play():
            return True
        if depth <= 0 or self.steps >= SEARCH_STEPS:
            return False
        exits = self.ordered_exits(room, prefer)
        for direction in exits:
            seen = _look_dir(direction)
            # A directional look prints the far room. Refresh the room we are in.
            self.room_now()
            if _closed(seen):
                continue
            if _shopish(seen) and not horse_in(seen):
                continue
            if not self.step(direction):
                continue
            here = self.room_now()
            if last_horse_event(h.console_tail()) != "lost" and (
                horse_standing(here) or horse_in(here)
            ):
                return True
            if self.find_playing(depth - 1, "", play):
                return True
            self.back()
            # Walked back into this room. Play again before the next exit.
            room = self.room_now()
            if play():
                return True
            if last_horse_event(h.console_tail()) != "lost" and (
                horse_standing(room) or horse_in(room)
            ):
                return True
        return False


def recover(log, check_stop, room_now, exits_of, console_text) -> str:
    """Find the horse, lead him, and walk back to the room where the hunt stopped."""
    log("STALL lost horse")
    text = console_text()
    room = room_now()
    search = _Search(log, check_stop, room_now, exits_of)
    ocarina_out = False
    try:
        # Ocarina is only for a lost horse. A follow or a horse already here
        # means normal movement and loot must not take it out.
        lost_now = horse_lost(text) and last_horse_event(text) != "follow"
        if lost_now:
            prefer = leave_dir(text)
            if prepare_ocarina(log, check_stop):
                ocarina_out = True
                found = search.find_playing(
                    SEARCH_DEPTH,
                    prefer,
                    lambda: play_here(log, check_stop, room_now),
                )
            else:
                found = search.find(SEARCH_DEPTH, prefer)
            if not found:
                log("FAULT lost horse")
                raise SystemExit(2)
            log("HORSE found")
        # Hands are free for lead, and the ocarina goes back once he is here.
        if ocarina_out:
            stow_ocarina()
            ocarina_out = False
        if not _lead():
            log("FAULT lost horse")
            raise SystemExit(2)
        log("HORSE lead")
        while search.trail:
            direction = BACK[search.trail[-1]]
            check_stop()
            chunk = _plain(h.send(direction, timeout=20))
            if "obvious exit" not in chunk.lower():
                log("FAULT lost horse")
                raise SystemExit(2)
            search.trail.pop()
            if "succeeds in following you" not in chunk.lower() and not horse_standing(room_now()):
                if not _lead():
                    log("FAULT lost horse")
                    raise SystemExit(2)
        room = room_now()
        if not horse_standing(room) and last_horse_event(console_text()) != "follow":
            log("FAULT lost horse")
            raise SystemExit(2)
        log("HORSE recovered")
        return room
    finally:
        if ocarina_out:
            stow_ocarina()


def _recent(text: str) -> str:
    text = text or ""
    return text[-160000:] if len(text) > 160000 else text


def ensure(log, check_stop, room_now, exits_of, console_text, room: str) -> str:
    """Keep the horse with the hunt. Recover him when he has wandered off."""
    check_stop()
    # The room passed in can be the look from before a fight. The horse may
    # have wandered off while that old look still listed him standing here.
    room = room_now()
    text = _recent(console_text())
    # A horse left at the stable is not lost. Searching for him walks past
    # targets and skips consider.
    if horse_stabled(text) and not horse_standing(room):
        return room
    standing = horse_standing(room)
    following = last_horse_event(text) == "follow"
    # Loot, score, and combat text often omit the horse. That is not a lost
    # horse. A wander or leave is a lost horse even when the arrival text
    # still names him. Recover and play the ocarina only then.
    if horse_lost(text) and not following:
        return recover(log, check_stop, room_now, exits_of, lambda: _recent(console_text()))
    if standing and not following:
        if not _lead():
            log("FAULT lost horse")
            raise SystemExit(2)
        log("HORSE lead")
        return room_now()
    return room
