"""Fixed-route hunt. One command at a time via cmds.txt. No model calls."""
import json
import re
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CMDS = ROOT / "cmds.txt"
OUT = ROOT / "play-console.txt"

# Lobby northeast door to the Queen Shelox corner. South of that corner is the shop.
# The east-then-west stretch repeats rooms. A hunt plan may repeat only its start, as the end.
# Shed southeast, post office southwest, Fools' Guild west, and All Jolson's east are not on this list.
TO_SHOP = [
    "northeast", "southeast", "southwest",
    "west", "west", "west", "northwest", "northwest", "north",
    "northwest", "north", "northwest",
    "northeast", "northeast", "northeast", "east", "east",
    "west", "west", "west", "southwest", "southwest", "west", "southwest", "west", "west",
]
# Out and back on the same Short Street rooms. Not a valid hunt plan: those rooms repeat.
DRUM_LOOP = (
    ["west", "west", "west"]
    + ["south"] * 12
    + ["north"] * 12
    + ["east", "east", "east"]
)
TO_TRAINER = [
    "east", "east", "northeast", "east", "northeast", "northeast",
    "east", "east", "east", "west", "west",
    "southwest", "southwest", "southwest",
    "southeast", "south", "southeast", "south", "southeast", "southeast",
    "east", "east", "east", "northeast", "northwest", "southwest",
]
SKILLS = [
    "adventuring.health",
    "fighting.melee.sword",
    "fighting.defence.dodging",
    "fighting.defence.parrying",
    "fighting.special.weapon",
    "fighting.special.tactics",
]
DIRS = [
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west", "up", "down",
]
# Hard skips only. An easy or weaker consider is a fight even for a troll,
# child, thief, mercenary, hawker, or gnoll.
HARD = (
    "wizard", "witch", "watch", "guard", "soldier", "captain", "priest",
    "shopkeeper", "shop owner", "shop keeper",
    "storekeeper", "store keeper", "store owner",
    "assassin", "hatchett", "robert",
    "pious", "believing", "preacher", "holy", "godly", "devout",
    "pietistic", "pietist", "priestess", "monk", "nun", "friar", "acolyte",
    "detritus", "dorfl", "carrot",
    "old lady", "old ladies", "old woman", "old women",
    "lamp", "signpost",
)


def hard_name(name: str) -> bool:
    """True when this NPC name is a HARD skip. A bodyguard is not a city guard."""
    low = (name or "").lower()
    bodyguard = re.search(r"\bbodyguards?\b", low) is not None
    for word in HARD:
        if word == "guard" and bodyguard:
            continue
        if word in low:
            return True
    return False


KEEP = (
    "short sword", "knobbly mace", "metal helm", "suede", "dark cloak", "sabre",
    "wooden bracelet", "scabbard", "backpack", "hauberk", "torch",
    "creator collector", "slip of paper", "turquoise", "ocarina",
)
SELL_KIND = (
    "shirt", "skirt", "trouser", "dress", "gown", "tunic", "boot", "shoe",
    "jacket", "coat", "hat", "cap", "glove", "sock", "belt", "sash", "sandal",
    "necklace", "ring", "jewel", "medallion", "earring", "amulet", "pendant",
    "knife", "dagger", "chain", "robe", "vest", "breeches", "hose",
    "jumper", "cutlass", "sabre", "pouch", "pipe",
)
FLOOR_SKIP = (
    "lamp", "lantern", "sign", "poster", "fixture", "notice", "board",
    "standing", "gibbet", "pole", "barrel", "fountain", "arch",
    "yellow bottle",
    "brass ring", "plain white shirt", "hole-ridden", "scuffed leather",
    "soft leather shoe", "hard leather boot",
    "horned dwarfish", "leather jerkin", "boxer shorts", "chamois",
    "leather breeches", "standard screwdriver",
)
# Never worth offering again. A full shop is not in this list.
REFUSAL = (
    "not worth enough", "no value", "not worth", "you're wearing", "you are wearing",
    "can not be sold", "cannot be sold", "it's stolen", "it is stolen",
)
FULL = ("shop is full", "shop full", "full up")


def status(msg: str) -> None:
    print(msg, flush=True)


_console_cache = {"size": -1, "text": ""}
_CONSOLE_LOCK = threading.Lock()


def console() -> str:
    """Keep the console in memory and read only the bytes added since last time."""
    with _CONSOLE_LOCK:
        if not OUT.exists():
            _console_cache["size"] = -1
            _console_cache["text"] = ""
            return ""
        size = _console_cache["size"]
        file_size = OUT.stat().st_size
        if file_size == size:
            return _console_cache["text"]
        if size < 0 or file_size < size:
            data = OUT.read_bytes()
            _console_cache["text"] = data.decode("utf-8", errors="replace")
            _console_cache["size"] = len(data)
            return _console_cache["text"]
        with OUT.open("rb") as handle:
            handle.seek(size)
            chunk = handle.read()
            # Record the bytes actually read. A size taken before the read can
            # sit behind a write that arrived during the read, and the next
            # poll would append that tail again.
            _console_cache["size"] = handle.tell()
        if chunk:
            _console_cache["text"] += chunk.decode("utf-8", errors="replace")
        return _console_cache["text"]


def pager_open(text: str) -> bool:
    """True while a Discworld pager is waiting for return."""
    low = text.lower()
    at = low.rfind("return to continue")
    if at < 0:
        return False
    return not re.search(r"(?m)^>", text[at:])


def send_stopped() -> bool:
    """True while the emergency stop is holding every sender."""
    return (ROOT / "send.stop").exists()


def dismiss_pager() -> None:
    """Advance a pager that stayed open after the session's short command read."""
    for _ in range(6):
        if send_stopped():
            return
        if not pager_open(plain(console_tail())):
            return
        with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("[[BLANK]]\n")
        deadline = time.time() + 6
        while time.time() < deadline:
            if not pager_open(plain(console_tail())):
                return
            time.sleep(0.15)


def is_room_look(cmd: str) -> bool:
    return cmd.strip().lower() in ("look", "l")


STASH_TIRED = "don't feel up to stashing anything"
STASH_TRIES = 2


def stash_tired(text: str) -> bool:
    """True when the horse refused a stash because the attempt is not ready yet."""
    return STASH_TIRED in plain(text or "").lower()


def stash_retry_command(cmd: str, reply: str) -> str:
    """Command to repeat after a saddlebags stash refusal."""
    if not stash_tired(reply):
        return ""
    low = (cmd or "").strip().lower()
    if low.startswith("stash ") or low.startswith("sta "):
        return cmd.strip()
    if low in ("loot", "shloot") or low.startswith("loot ") or "sta coins" in low:
        return "sta coins"
    return ""


def send(cmd: str, timeout: float = 40) -> str:
    """Append one command. A tired stash waits 10 seconds and retries."""
    chunk = _send_once(cmd, timeout)
    retry = stash_retry_command(cmd, chunk)
    latest = chunk
    tries = 0
    while retry and stash_tired(latest) and tries < STASH_TRIES:
        tries += 1
        status("stash wait")
        time.sleep(3)
        latest = _send_once(retry, max(timeout, 20))
        chunk = (chunk or "") + "\n" + (latest or "")
    return chunk


def _send_once(cmd: str, timeout: float = 40) -> str:
    """Append one command. A queued prompt is not the result."""
    if send_stopped():
        status("send stopped")
        raise SystemExit(0)
    if is_room_look(cmd) and still_fighting(plain(console_tail())):
        status("skip look during combat")
        return console()[max(0, len(console()) - 4000) :]
    dismiss_pager()
    mark = len(console())
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    deadline = time.time() + timeout
    chunk = ""
    while time.time() < deadline:
        text = console()
        if len(text) < mark:
            mark = 0
        chunk = text[mark:]
        token = f">> {cmd!r}"
        if token not in chunk:
            time.sleep(0.2)
            continue
        after = plain(chunk.split(token, 1)[1])
        low = after.lower()
        queued = low.rfind("queued command")
        arrived = low.rfind("obvious exit")
        if pager_open(after):
            dismiss_pager()
            continue
        if cmd in DIRS and arrived >= 0 and arrived > queued:
            time.sleep(0.1)
            status(cmd)
            return console()[mark:]
        if cmd in DIRS and ("locked" in low or "can't go" in low or "cannot go" in low or "doesn't work" in low or "what?" in low or "try something else" in low):
            halt(f"blocked {cmd}")
        if cmd in DIRS and arrived < 0 and "can't" not in low and "cannot" not in low and "what?" not in low and "doesn't work" not in low and "try something else" not in low:
            time.sleep(0.3)
            continue
        # Inventory queued behind loot can show a prompt before the carrying line.
        if cmd in ("inv", "i"):
            if "you are" not in low:
                time.sleep(0.2)
                continue
        # A look queued behind loot prints a prompt before the room text.
        if cmd == "look":
            if arrived >= 0 and arrived > queued:
                time.sleep(0.4)
                status(cmd)
                return console()[mark:]
            time.sleep(0.3)
            continue
        # clubiai queues the warcry and iai. The first prompt is not the fight.
        if cmd.lower().startswith("clubiai "):
            low_after = after.lower()
            failed = (
                "syntax" in low_after
                or "what?" in low_after
                or "cannot find any living" in low_after
                or "can't muster the energy" in low_after
                or "cannot muster the energy" in low_after
                or "you cannot attack" in low_after
                or 'cannot find "sabre"' in low_after
            )
            if not failed and not iai_started(after) and not fight_won(after):
                time.sleep(0.2)
                continue
        # Shoe chatter keeps printing after the prompt. A prompt already seen is enough.
        if not re.search(r"(?m)^>", after):
            time.sleep(0.2)
            continue
        prompt_at = max(after.rfind("\n>"), 0 if after.startswith(">") else -1)
        # A queued command prints a prompt before its real reply. That prompt is not the result.
        if queued >= 0:
            queued_end = after.find("\n", queued)
            rest = after[queued_end + 1 :] if queued_end >= 0 else ""
            # A queued reply is often printed on the prompt line, as in
            # "> The fat man is a lot weaker than you." That line is the result.
            rest_lines = []
            for line in rest.splitlines():
                piece = line.strip()
                if piece.startswith(">"):
                    piece = piece[1:].strip()
                if piece:
                    rest_lines.append(piece)
            if not rest_lines:
                time.sleep(0.2)
                continue
        # An alias definition stores semicolon steps. It does not run them.
        alias_def = cmd.lower().startswith("alias ") or cmd.lower().startswith("unalias ")
        # dgroom and vittle expand into queued horse-care steps. The first
        # prompt is not the end of that alias.
        horse_alias = cmd.lower() == "dgroom" or cmd.lower().startswith("vittle")
        sharpen_alias = cmd.lower() == "sharpen"
        if not alias_def and (cmd in ("loot", "sellloot", "sh", "shloot", "sellbp", "stats") or cmd.startswith("sellbp ") or ";" in cmd or horse_alias or sharpen_alias):
            if fight_bail_now():
                status(f"bail during {cmd}")
                return console()[mark:]
            # Discworld prints the queued steps, then a prompt, then runs the
            # rest. That first prompt is not the end of dgroom or sharpen.
            if horse_alias or sharpen_alias:
                recent = low[-500:]
                queued_left = recent.rfind("queued command") > recent.rfind(">")
                if cmd.lower() == "dgroom":
                    # Hay or oats stash the sacks before grooming starts.
                    # A groom run is finished only when the towel goes back.
                    grooming = (
                        "grooming kit" in low
                        or "huge brown towel" in low
                        or "curry comb" in low
                        or "dandy brush" in low
                        or "preparing to groom" in low
                    )
                    if grooming:
                        finished = (
                            "you stash the huge brown towel" in low
                            and not queued_left
                        )
                    else:
                        finished = (
                            "you stash" in low
                            and "sacks" in low
                            and not queued_left
                        )
                elif sharpen_alias:
                    # Hone prints before the alias puts the oilstone back.
                    # Returning on the hone line leaves the next command queued.
                    finished = (
                        "you put the oil can" in low
                        or "you put the oilstone" in low
                    ) and not queued_left
                    if not finished and not queued_left and (
                        "cannot find" in low or "can't find" in low or "no match" in low
                    ):
                        finished = True
                else:
                    finished = (
                        "you stash" in low and "sacks" in low and not queued_left
                    )
                if not finished:
                    time.sleep(0.3)
                    continue
            else:
                # Horse and street chatter keep the console growing. A finished
                # alias has no queued step left, so silence is not required.
                recent = low[-800:]
                queued_at = recent.rfind("queued command")
                prompt_at = recent.rfind(">")
                if queued_at > prompt_at:
                    time.sleep(0.3)
                    continue
        elif cmd.startswith("consider "):
            if not any(
                word in low
                for word in (
                    "than you",
                    "easy target",
                    "equal",
                    "stronger",
                    "tougher",
                    "deadly",
                    "pretty nasty",
                    "don't-even-think",
                    "don't even think",
                    "cannot find",
                    "no match",
                )
            ):
                time.sleep(0.1)
                continue
        else:
            time.sleep(0.4)
        status(cmd)
        return console()[mark:]
    if cmd in DIRS and "obvious exit" in plain(console()[mark:]).lower():
        status(cmd)
        return console()[mark:]
    status(f"WAIT {cmd}")
    if cmd in DIRS:
        halt(f"no room after {cmd}")
    return chunk


def since_move(text: str) -> str:
    """Log after the latest movement echo."""
    last = -1
    for step in DIRS:
        token = f">> {step!r}"
        at = text.rfind(token)
        if at > last:
            last = at
    return text[last:] if last >= 0 else text


def close_fight() -> None:
    """Mark the current fight over when the opponent left without a kill line."""
    global _fight_closed_at
    _fight_closed_at = len(console())


def combat_after_kill(text: str) -> bool:
    """True when combat lines continue after the latest kill."""
    low = plain(text).lower()
    kill_at = max(low.rfind("you kill"), low.rfind("deals the death blow"))
    if kill_at < 0:
        return False
    after = low[kill_at:]
    moved = max((after.rfind(f">> '{step}'") for step in DIRS), default=-1)
    # A move after the kill does not end combat when Hp or attacks continue.
    tail = after[moved:] if moved >= 0 else after
    return (
        "hp:" in tail
        or "punches at you" in tail
        or "attacks you" in tail
        or "stabs you" in tail
        or "slashes at you" in tail
    )


def remaining_foe(text: str, fallback: str) -> str:
    """Last opponent still hitting after a kill, or the original target."""
    low = plain(text).lower()
    kill_at = max(low.rfind("you kill"), low.rfind("deals the death blow"))
    tail = low[kill_at:] if kill_at >= 0 else low[-2000:]
    killed = ""
    dead = re.search(
        r"(?:you kill|deals the death blow to) (?:the |a |an )?([a-z][a-z0-9' \-]{1,40})",
        tail,
    )
    if dead:
        killed = dead.group(1).strip().split()[-1]
    hits = re.findall(
        r"(?:the |a |an )?([a-z][a-z0-9' \-]{1,40}?) "
        r"(?:punches|kicks|pokes|tickles|thrusts|swings|slashes|stabs|hits|"
        r"slices|cuts|bites|claws|smashes|pierces|crushes|shoves|impales|"
        r"scratches|dodges|exclaims)",
        tail,
    )
    if not hits:
        return fallback
    for hit in reversed(hits):
        word = hit.strip().split()[-1]
        if word and word != killed and not word.startswith("you"):
            return word
    return hits[-1].strip().split()[-1]


def next_fight_target(text: str, idword: str) -> str:
    """After the bodyguard dies, specials go to whoever is attacking us."""
    foe = remaining_foe(text, idword)
    if _fight_guard and foe == _fight_guard:
        for ally in _fight_allies:
            if ally and " " not in ally:
                return ally
    return foe


def still_fighting(text: str) -> bool:
    low = text.lower()
    if _fight_closed_at and len(text) >= _fight_closed_at:
        after = text[_fight_closed_at:].lower()
        prepare = after.rfind("you prepare")
        while prepare >= 0 and after.startswith("you prepare to shout", prepare):
            prepare = after.rfind("you prepare", 0, prepare)
        if "hp:" not in after and prepare < 0:
            return False
    kill_at = max(
        low.rfind("you kill"),
        low.rfind("deals the death blow"),
        low.rfind("you stop hunting"),
        low.rfind("your feet run away"),
        low.rfind("cannot find any living"),
        low.rfind("hasty retreat"),
    )
    # "You prepare to shout" is the warcry, not a fight. A failed iai after
    # that line used to leave the fight watcher drawing the sabre forever.
    prepare = low.rfind("you prepare")
    while prepare >= 0 and low.startswith("you prepare to shout", prepare):
        prepare = low.rfind("you prepare", 0, prepare)
    busy = max(low.rfind("hp:"), prepare)
    left = low.rfind("you are not fighting")
    died = max(low.rfind("disembodied"), low.rfind("you die"))
    retreat = low.rfind("hasty retreat")
    if left > busy or died > busy or retreat > busy:
        return False
    if busy < 0 or busy <= kill_at:
        return False
    # An old Hp line stays in the log after the fight. A later look or sheathe
    # with no newer Hp line means that fight is over. A direction command does
    # not end the fight when combat was already underway or hits continue.
    quiet = max(
        low.rfind(">> 'look'"),
        low.rfind(">> 'l'"),
        low.rfind(">> 'sheathe"),
        low.rfind(">> 'sh'"),
    )
    moved = max(low.rfind(f">> '{step}'") for step in DIRS)

    def combat_bits(chunk: str) -> bool:
        return (
            "hp:" in chunk
            or "attacks you" in chunk
            or "punches at you" in chunk
            or "stabs you" in chunk
            or "slashes at you" in chunk
            or "thrusts at you" in chunk
            or "hits you" in chunk
        )

    def later_peace(after_at: int) -> bool:
        """True when commands after this Hp show the fight already ended."""
        dirs_after = sum(low[after_at:].count(f">> '{step}'") for step in DIRS)
        other = False
        chunk = low[after_at:]
        idx = 0
        while True:
            cut = chunk.find(">> '", idx)
            if cut < 0:
                break
            end = chunk.find("'", cut + 4)
            cmd = chunk[cut + 4:end] if end > 0 else ""
            if cmd and cmd not in DIRS:
                other = True
                break
            idx = cut + 4
        return other or dirs_after >= 2

    if quiet > busy:
        after = low[quiet:]
        ended = max(
            low.rfind("you kill"),
            low.rfind("deals the death blow"),
            low.rfind("you are not fighting"),
        )
        return combat_bits(after) and ended < quiet
    if moved > busy:
        after = low[moved:]
        if combat_bits(after):
            return True
        # One step during an open fight can land before the next Hp line.
        # A later peaceful command means that Hp was not an ongoing fight.
        if later_peace(busy):
            return False
        if quiet < 0:
            return False
        return busy > quiet
    return quiet < busy


def last_echo_at(text: str) -> int:
    """Last real command echo. Pager blanks are echoed as >> ''."""
    cut = text.rfind(">> ")
    while cut >= 0:
        newline = text.find("\n", cut)
        line = text[cut:] if newline < 0 else text[cut:newline]
        if line.strip() not in (">> ''", '>> ""'):
            return cut
        cut = text.rfind(">> ", 0, cut)
    return -1


def latest_room(text: str) -> str:
    """Current room only. Discworld output rarely has a blank line before the exits."""
    # Lowercasing the whole console is about a second once the log passes 60 MB.
    if len(text) > 240000:
        tail = text[-240000:]
        cut = tail.find("\n")
        if cut >= 0:
            tail = tail[cut + 1 :]
        if "obvious exit" in tail.lower():
            text = tail
    low = text.lower()
    cut = last_echo_at(text)
    boot = low.rfind("booted out")
    if boot > cut:
        newline = text.find("\n", boot)
        text = text[newline + 1 :] if newline >= 0 else text
    elif cut >= 0:
        newline = text.find("\n", cut)
        text = text[newline + 1 :] if newline >= 0 else text
    if "obvious exit" in text.lower():
        return text
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return text[-2500:]
    start = text.rfind("\n\n", 0, at)
    if start >= 0 and at - start < 2500:
        return text[start:]
    return text[max(0, at - 1800) :]


def exits_of(room: str) -> list[str]:
    room = plain(room)
    low = room.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return []
    blob = " ".join(room[at:].splitlines()[:5]).lower()
    blob = blob.split(">")[0]
    stop = blob.find(".")
    if stop >= 0:
        blob = blob[:stop]
    blob = blob.replace(" and ", ", ")
    found = []
    for direction in DIRS:
        if re.search(rf"\b{direction}\b", blob):
            found.append(direction)
    return found


def halt(why: str) -> None:
    status(f"HALT {why}")
    raise SystemExit(2)


_spec_at = 0
_spec_stop = False
_spec_i = 0
# Both hands are weapons. Skip berserk and charge. Beat needs an armed foe, so it stays out.
# Fight opener: draw the club into the left hand, warcry, then iai with the sabre.
# Then the 10-command special rotation: feint, crush, impale, behead,
# smash, slice, pierce, riposte, shove, trip.
# A hard failure drops that special for the rest of the session.
ROTATE = (
    "feint {id} with sabre",
    "crush {id} at {zone} with club",
    "impale {id} at {zone} with sabre",
    "behead {id} with sabre",
    "smash {id} with club",
    "slice {id} with sabre",
    "pierce {id} with sabre",
    "riposte {id} with sabre",
    "shove {id}",
    "trip {id}",
)
SPECIAL_GP = {
    "feint": 15,
    "crush": 45,
    "impale": 45,
    "behead": 45,
    "smash": 35,
    "slice": 35,
    "pierce": 35,
    "riposte": 25,
    "shove": 30,
    "trip": 30,
}
CRUSH_ZONES = ("skull", "ribs", "kneecaps")
IMPALE_ZONES = ("guts", "head", "back")
_crush_i = 0
_impale_i = 0
_dropped: set[str] = set()
FAIL = (
    "cannot be used",
    "need at least one hand",
    "free hand",
    "don't know",
    "do not know",
    "what?",
    "try something else",
    "see syntax",
    "no way",
    "not able",
    "you can't",
    "you cannot",
    "doesn't work",
)
_fight_closed_at = 0
# Kicklebury, north of the Tenth Egg junction, to Sergeant Bacchus.
# The script stops if a step is not on the obvious-exits line.
FROM_KICKLEBURY = [
    "north",
    "northeast",
    "north",
    "northeast",
    "north",
    "east",
    "east",
    "southeast",
    "east",
    "east",
    "southeast",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "east",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "northeast",
    "northwest",
    "northwest",
    "northwest",
    "southwest",
    "southwest",
    "northwest",
]


def shake_follower(chunk: str) -> None:
    """Leave the wimpy room before sheathe, sip, or look.

    The log shows the fighter arrive from the flee exit while weapons are
    being sheathed. One more move makes that arrival an empty room. Do not
    take the exit they are arriving from.
    """
    low = chunk.lower()
    at = low.rfind("your feet run away")
    if at < 0:
        return
    room = latest_room(chunk[:at] + chunk[at:])
    found = exits_of(room)
    tail = low[at:]
    arrived = ""
    match = re.search(r"arrives from the ([a-z]+)", tail)
    if match:
        arrived = match.group(1)
    choices = [step for step in found if step != arrived] or found
    if not choices:
        status("flee but no exit")
        return
    step = choices[0]
    status(f"shake {step}")
    moved = send(step)
    again = moved.lower()
    follow = re.search(r"arrives from the ([a-z]+)", again)
    if not follow and "your feet run away" not in again:
        return
    came = follow.group(1) if follow else BACK.get(step, "")
    found = exits_of(moved)
    nxt = [item for item in found if item != came and item != BACK.get(step, "")] or [
        item for item in found if item != came
    ]
    if not nxt:
        return
    status(f"shake {nxt[0]}")
    send(nxt[0])


def fight_won(text: str) -> bool:
    """True when this fight ended in a kill, including a horse death blow."""
    low = plain(text).lower()
    return "you kill" in low or "deals the death blow" in low


def target_lost(chunk: str, idword: str) -> bool:
    """True when the fight target has left and combat has stopped."""
    low = chunk.lower()
    if fight_won(chunk):
        return False
    lost_at = max(
        low.rfind("someone leaves"),
        low.rfind("cannot find any living"),
        low.rfind("you are not fighting"),
        low.rfind(f"{idword.lower()} leaves"),
        low.rfind("hasty retreat"),
    )
    if lost_at < 0:
        return False
    hp_at = low.rfind("hp:")
    if hp_at > lost_at:
        return False
    # The move or the kill already printed the room. Do not look again.
    room = latest_room(console())
    if "obvious exit" not in plain(room).lower():
        room = room_with_exits(room)
    names = " ".join(beings(room)).lower()
    return idword.lower() not in names


def wait_kill(idword: str, started: str) -> str:
    """Stay until the fight ends. A timeout is not a move."""
    global _spec_at, _spec_stop, _spec_i, _fight_pulled, _fight_mark
    _spec_at = 0
    _spec_stop = False
    _spec_i = 0
    mark = len(console()) - len(started)
    if mark < 0:
        mark = 0
    _fight_pulled = idword
    _fight_mark = mark
    last_len = len(console())
    last_change = time.time()
    looked_stall = False
    last_blow = time.time()
    last_combat_at = -1
    while True:
        text = console()
        if len(text) != last_len:
            last_len = len(text)
            last_change = time.time()
            looked_stall = False
        chunk = text[mark:]
        low = chunk.lower()
        combat_at = max(
            low.rfind("hp:"),
            low.rfind("you kill"),
            low.rfind("thrusts at you"),
            low.rfind("attacks you"),
            low.rfind("slashes at you"),
            low.rfind("hits you"),
        )
        if combat_at > last_combat_at:
            last_combat_at = combat_at
            last_blow = time.time()
        if "your feet run away" in low:
            status(f"fled {idword}")
            shake_follower(chunk)
            return chunk
        if unprovoked_damage(chunk, idword):
            joined = joined_attackers(chunk, idword)
            who = joined[-1] if joined else "attacker"
            status(f"unpulled hit from {who}")
            return "UNPROVOKED"
        pair = hp_pair(text[-5000:])
        if below_70(pair):
            status(f"hp under 70 {pair[0]}/{pair[1]}")
            return "BAIL"
        if fight_won(chunk):
            time.sleep(1.6)
            text = console()
            chunk = text[mark:]
            low = chunk.lower()
            if still_fighting(chunk) or combat_after_kill(chunk):
                idword = next_fight_target(chunk, idword)
                _fight_pulled = idword
                status(f"still fighting {idword}")
                continue
            status(f"killed {idword}")
            return chunk
        if "you are not fighting" in low and not fight_won(chunk):
            # The target left or the fight never started. An old Hp line must
            # not keep the hunt standing here.
            status(f"fight ended {idword}")
            return chunk
        if target_lost(chunk, idword):
            status(f"lost {idword}")
            return "LOST"
        if still_fighting(chunk):
            # A target can leave without a kill line. Old room text still names
            # the thief, so target_lost stays false and the hunt stands still.
            if time.time() - last_blow > 40:
                status(f"fight quiet {idword}")
                return "LOST"
            draw_for_combat()
            try_special(idword, low)
            # Do not look during combat. A look is treated as the end of the fight.
            time.sleep(0.4)
            continue
        time.sleep(1.5)
        text = console()
        chunk = text[mark:]
        low = chunk.lower()
        if fight_won(chunk):
            if still_fighting(chunk) or combat_after_kill(chunk):
                idword = next_fight_target(chunk, idword)
                _fight_pulled = idword
                continue
            status(f"killed {idword}")
            return chunk
        if target_lost(chunk, idword):
            status(f"lost {idword}")
            return "LOST"
        if still_fighting(chunk):
            if time.time() - last_blow > 40:
                status(f"fight quiet {idword}")
                return "LOST"
            continue
        status(f"ended {idword}")
        return chunk


_sip_armed = True


DAMAGE_TO_US = re.compile(
    r"\b(?:hits you|hitting you|bruises your|punches at you|kicks out at you|"
    r"kicks you|slices you|cuts you|cuts your|stabs you|bites you|nibbles you|nibbles at you|nibbles your|"
    r"converges on you|smashes you|pierces you|claws you|crushes you|"
    r"thrusts at you|slashes at you|swings at you|shoves you|nicks your|"
    r"scratches your|impales you|moves aggressively towards you)\b",
    re.I,
)

_fight_pulled = ""
_fight_mark = 0
_fight_allies: list[str] = []
_fight_guard = ""


def _pulled_named(pulled: str, low: str) -> bool:
    """True when this line names the mob we chose to fight."""
    pulled = (pulled or "").lower().strip()
    if not pulled:
        return False
    # Discworld pluralises the pulled target once a second one is present:
    # "One of the accountants swings at you" is still this fight.
    forms = {pulled, pulled + "s", pulled + "es"}
    if pulled.endswith("y") and len(pulled) > 1 and pulled[-2] not in "aeiou":
        forms.add(pulled[:-1] + "ies")
    if pulled.endswith("s"):
        forms.add(pulled[:-1])
    return any(re.search(rf"\b{re.escape(form)}\b", low) for form in forms if form)


def joined_attackers(chunk: str, pulled: str) -> list[str]:
    """Ids of fighters who hit us without being the pulled target."""
    pulled = (pulled or "").lower().strip()
    found = []
    for raw in plain(chunk).splitlines():
        low = raw.strip().lower()
        if not low or low.startswith("you ") or low.startswith(">>"):
            continue
        if not DAMAGE_TO_US.search(low):
            continue
        if _pulled_named(pulled, low):
            continue
        if pulled and re.search(r"\b(?:someone|something)\b", low):
            continue
        words = re.findall(r"[a-z][a-z'-]*", low)
        if not words:
            continue
        foe = words[-1] if words[-1] not in ("you", "your") else (words[-2] if len(words) > 1 else "")
        # "The furious mother punches at you" ends with you. Use the noun before the verb.
        verb = DAMAGE_TO_US.search(low)
        if verb:
            before = re.findall(r"[a-z][a-z'-]*", low[: verb.start()])
            if before:
                foe = before[-1]
        if foe and foe not in found and foe not in ("you", "your", "the", "a", "an"):
            found.append(foe)
    return found


def unprovoked_damage(chunk: str, pulled: str) -> bool:
    """True when a mob we did not pull attacks us.

    A thrust, shove, or absorbed blow still counts. Waiting for a clean
    damage verb let an unpulled attacker keep hitting through sheathe and loot.
    """
    pulled = (pulled or "").lower().strip()
    for raw in plain(chunk).splitlines():
        low = raw.strip().lower()
        if not low or low.startswith("you ") or low.startswith(">>"):
            continue
        if not DAMAGE_TO_US.search(low):
            continue
        if _pulled_named(pulled, low):
            continue
        # A dark room calls the pulled opponent someone. That hit is this fight.
        if pulled and re.search(r"\b(?:someone|something)\b", low):
            continue
        # Attacking a bodyguard pulls the protectee. Those hits are this fight.
        if pulled and any(_pulled_named(ally, low) for ally in _fight_allies):
            continue
        return True
    return False


def fight_bail_now() -> bool:
    """True when the current fight must stop for unpulled damage or low hp."""
    if not _fight_mark:
        return False
    text = console()
    moved = since_move(text)
    move_at = len(text) - len(moved)
    # A later step means this fight room is behind us.
    if move_at > _fight_mark:
        return False
    chunk = text[_fight_mark:] if _fight_mark <= len(text) else text[-8000:]
    if below_70(hp_pair(text[-5000:])):
        return True
    return unprovoked_damage(chunk, _fight_pulled)


def below_70(pair: tuple[int, int] | None) -> bool:
    """True when hit points have dropped below 70%."""
    if not pair or pair[1] <= 0:
        return False
    return pair[0] * 10 < pair[1] * 7


def route_retreat(steps: list[str]) -> list[str]:
    """Walk the next route steps forward, one command at a time. Never step back.

    Each direction is sent on its own. A typed semicolon line is one
    Discworld command, and this walk does not create an alias.
    Those steps are counted as completed route steps, so a restart
    continues after them and does not walk the same rooms again.
    Fewer than three steps are taken when the route is ending.
    """
    trio = [step for step in steps[:3] if step]
    for step in trio:
        send(step, timeout=25)
    status("retreat " + " ".join(trio))
    return trio


def hp_pair(text: str) -> tuple[int, int] | None:
    hits = list(re.finditer(r"hp:\s*(\d+)\s*\((\d+)\)", text.lower()))
    if not hits:
        return None
    return int(hits[-1].group(1)), int(hits[-1].group(2))


def console_tail(limit: int = 160000) -> str:
    """Recent console text, starting on a line boundary."""
    text = console()
    if len(text) <= limit:
        return text
    cut = text.find("\n", len(text) - limit)
    return text[cut + 1 :] if cut >= 0 else text[-limit:]


def last_move() -> str:
    """Latest compass move echoed in the console."""
    text = plain(console_tail()).lower()
    last = -1
    found = ""
    for step in DIRS:
        at = text.rfind(f">> '{step}'")
        if at > last:
            last = at
            found = step
    return found


def sip_until_clear() -> bool:
    """Sip until the drink lands. Combat can smash the waterskin away."""
    for _ in range(12):
        sipped = send("sip waterskin", timeout=15).lower()
        if "closed" in sipped:
            send("open waterskin")
            continue
        if "prevent" in sipped or "smash" in sipped or "away from your mouth" in sipped:
            status("sip prevented")
            continue
        if "what?" in sipped or "cannot find" in sipped or "no match" in sipped:
            sipped = send("sip from waterskin", timeout=15).lower()
            if "prevent" in sipped or "smash" in sipped or "away from your mouth" in sipped:
                status("sip prevented")
                continue
        return True
    return False


def maybe_sip(text: str) -> None:
    """Sip in place. Do not step back.

    A hunt leaves a fight by taking the next three route steps forward.
    The waterskin stays worn. Do not get a tea bottle from the backpack.
    """
    global _sip_armed
    pair = hp_pair(text[-5000:])
    if not pair:
        return
    cur, full = pair
    # Sip when hit points fall below 60%.
    if cur * 5 >= full * 3:
        _sip_armed = True
        return
    if not _sip_armed:
        return
    status(f"sip hp {cur}/{full}")
    landed = sip_until_clear()
    if landed:
        _sip_armed = False


def _not_fighting_target(result: str, idword: str) -> bool:
    """True when this command was refused because we are not fighting idword."""
    for match in re.finditer(r"not fighting", result):
        if idword in result[match.start(): match.start() + 48]:
            return True
    return False


def try_special(idword: str, low: str = "") -> None:
    """Cycle the special rotation when guild points cover the next command."""
    global _spec_at, _spec_stop, _spec_i, _crush_i, _impale_i
    if _spec_stop:
        return
    # "not fighting her" is a miss on someone else still in the fight log.
    # Only a wimpy flee in this fight stops the rotation before the next send.
    if "your feet run away" in low or "your feet run away" in console()[-4000:].lower():
        _spec_stop = True
        return
    # _spec_at is an index in the whole console. A sliding tail makes a newer
    # Gp line look older, so the rotation stopped after the first specials.
    text = console()
    start = _spec_at if 0 <= _spec_at <= len(text) else 0
    hits = list(re.finditer(r"gp:\s*(\d+)", text[start:].lower()))
    if not hits or (start and hits[-1].start() == 0):
        return
    gp = int(hits[-1].group(1))
    live = [cmd for cmd in ROTATE if cmd not in _dropped]
    if not live:
        return
    template = live[_spec_i % len(live)]
    verb = template.split()[0]
    if gp < SPECIAL_GP.get(verb, 15):
        return
    _spec_at = start + hits[-1].start()
    _spec_i += 1
    zone = ""
    if verb == "crush":
        zone = CRUSH_ZONES[_crush_i % len(CRUSH_ZONES)]
        _crush_i += 1
    elif verb == "impale":
        zone = IMPALE_ZONES[_impale_i % len(IMPALE_ZONES)]
        _impale_i += 1
    result = send(template.format(id=idword, zone=zone), timeout=12).lower()
    if "your feet run away" in result or _not_fighting_target(result, idword):
        _spec_stop = True
        return
    # "You can't muster the energy" is low guild points, not a bad command.
    # "You cannot kick X because you are not fighting" is the wrong target.
    if (
        "muster" not in result
        and "not fighting" not in result
        and any(bad in result for bad in FAIL)
    ):
        _dropped.add(template)
        status("drop " + template.split()[0])


TARGETS_PATH = ROOT / "targets.json"

# Display order is easiest to hardest. Match longer phrases before shorter ones.
CONSIDER_MATCH = (
    ("utterly_insane", ("utterly insane",)),
    ("dont_think", ("don't-even-think-about-it", "don't even think", "don't think about it")),
    ("pretty_nasty", ("pretty nasty",)),
    ("lot_tougher", ("a lot tougher",)),
    ("slightly_tougher", ("slightly tougher",)),
    ("tougher", ("tougher than you",)),
    ("equal", ("about equal", "equal with you")),
    ("slightly_weaker", ("slightly weaker",)),
    ("lot_weaker", ("a lot weaker",)),
    ("weaker", ("weaker than you",)),
    ("easy", ("easy target",)),
    ("look_down", ("look down on",)),
    ("too_weak", ("too weak to bother",)),
)

CONSIDER_DEFAULTS = {
    "too_weak": False,
    "look_down": False,
    "easy": True,
    "lot_weaker": True,
    "weaker": True,
    "slightly_weaker": True,
    "equal": False,
    "slightly_tougher": False,
    "tougher": False,
    "lot_tougher": False,
    "pretty_nasty": False,
    "dont_think": False,
    "utterly_insane": False,
}


def consider_key(text: str) -> str:
    """Consider-result key for a consider reply, or empty when none match."""
    low = plain(text).lower()
    for key, markers in CONSIDER_MATCH:
        if any(marker in low for marker in markers):
            return key
    return ""


def target_ticks() -> dict[str, bool]:
    """Ticked consider results. Missing file or key keeps the default."""
    ticks = dict(CONSIDER_DEFAULTS)
    try:
        raw = TARGETS_PATH.read_text(encoding="utf-8")
    except OSError:
        return ticks
    try:
        import json

        data = json.loads(raw)
    except ValueError:
        return ticks
    if not isinstance(data, dict):
        return ticks
    for key in CONSIDER_DEFAULTS:
        if key in data:
            ticks[key] = bool(data[key])
    return ticks


def warcry_text() -> str:
    """Warcry shout from the Targets tab. Semicolons would break the clubiai alias."""
    text = "choo looking at?"
    try:
        import json

        data = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return text
    if isinstance(data, dict):
        saved = str(data.get("warcry") or "").replace(";", " ").replace('"', "").strip()
        if saved:
            return saved
    return text


def apply_warcry() -> None:
    """Set the cry alias to the Targets warcry. Leave clubiai unchanged."""
    send("alias cry warcry " + warcry_text())


def consider_ok(text: str) -> bool:
    """Attack only consider results ticked on the Targets tab."""
    key = consider_key(text)
    if not key:
        return False
    return target_ticks().get(key, False)


def plain(text: str) -> str:
    # Some room lines end a colour with a broken tail such as ESC[39;49m0m.
    text = re.sub(r"\x1b\[[0-9;]*m(?:\d+m)?", "", text)
    # A wrapped exit line can lose the escape and leave 39;49m in front of
    # the next direction. The leftover m hides east from a word match.
    return re.sub(r"(?<![\d;])\d{1,3}(?:;\d{1,3})+m", "", text)


def after_exits(room: str) -> str:
    """Lines after the latest exit list, before the next command."""
    text = plain(room)
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return ""
    tail = text[at:]
    # The exit list can wrap onto the next line, and that continuation is
    # directions such as "southwest and northwest", not people.
    sentence_end = tail.find(".")
    if sentence_end >= 0:
        tail = tail[sentence_end + 1:]
    else:
        newline = tail.find("\n")
        tail = tail[newline + 1:] if newline >= 0 else ""
    tail = re.sub(r"^(?:\s|\d+;\d+m|\d+m)+", "", tail)
    cut = tail.find(">>")
    tail = tail[:cut] if cut >= 0 else tail
    # A wrapped person line can continue after a map glyph, as in
    # "/         standing here." The glyph must not sit between "are" and the posture.
    return "\n".join(strip_map(line) for line in tail.splitlines())


POSTURE = (
    "standing|sitting|lying|wandering|stumbling|walking|lurking|"
    "waiting|leaning|trudging|sneaking|fighting|perched|staring|"
    "capering|hopping|pottering|flying|ambling|zipping|weaving|scuttling|"
    "slouching|loitering"
)
# Stop a name at its own is/are, so an unknown posture cannot glue
# that being onto the next one. A being starts the line or follows and/comma,
# so a posture tail such as "about" is not itself a name.
_BEING_NAME = r"(?:(?!\b(?:is|are)\b).)+?"
_BEING_AT = rf"(?:^|[,;.] |\band )(?:[^A-Za-z]+)?({_BEING_NAME}) (?:is|are) (?:{POSTURE})\b"
# Scenery. Never consider, iai, or otherwise attack these.
NEVER_TARGET = ("it", "lamp", "signpost", "horse", "dobin")
STREET_WORDS = (
    "street", "walk", "way", "avenue", "path", "road", "lane", "alley",
    "plaza", "square", "bridge", "junction", "parade", "broadway", "maul",
    "boardwalk", "cham", "sator", "filigree", "kicklebury", "turnwise",
    "widdershins", "soap",
)
OFF_STREET = (
    "classroom", "institute", "fish market", "fish markets", "marketplace",
    "shop", "store", "stall", "counter", "house", "foyer", "pagoda",
    "pub", "tavern", "vault", "cell", "courtyard", "bedroom", "forge",
    "smithy", "tent", "emporium", "temple", "guild", "watch house",
    "bank", "armoury", "training", "practice", "office", "corridor",
    "hallway", "landing", "kitchen", "restaurant", "eating house",
)
COUNTS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
PREY_ID = {
    "rats": "rat", "cats": "cat", "crows": "crow", "pigeons": "pigeon",
    "cockroaches": "cockroach", "dogs": "dog", "frogs": "frog", "crabs": "crab",
    "seagulls": "seagull",
}


def strip_map(name: str) -> str:
    """Drop leading map glyphs such as $ so 'A rat' is still an A/An being."""
    name = re.sub(r"^(?:[^A-Za-z]+|[xX](?=\s*[|/\\]))+", "", name).strip()
    return name


def clean_being(name: str) -> str:
    """Drop scenery clauses. A street lamp is never a living name."""
    name = strip_map(name)
    name = re.sub(r"\s+(?:is|are)\s+.*$", "", name, flags=re.I).strip()
    name = re.sub(r"\s+perched on (?:the )?(?:street )?lamp\b.*$", "", name, flags=re.I).strip()
    name = re.sub(r"^on (?:the )?(?:street )?lamp\b\s*", "", name, flags=re.I).strip()
    name = re.sub(r"^(?:a|an)\s+", "", name, flags=re.I).strip()
    low = name.lower().strip(".")
    if not name or low in NEVER_TARGET or low.endswith(" lamp") or low == "street lamp":
        return ""
    if re.search(r"\blamp\b", low) and not iai_prey(name):
        return ""
    if re.search(r"\bsignposts?\b", low):
        return ""
    return name


def beings(room: str) -> list[str]:
    """Every living name after the exit line, including groups."""
    blob = " ".join(after_exits(room).split())
    found = []
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip()
            if not name:
                continue
            count = 1
            low = name.lower()
            for word, number in COUNTS.items():
                if low.startswith(word + " "):
                    count = number
                    name = name[len(word):].strip()
                    break
            name = clean_being(name)
            if count > 1 and name:
                name = singular_being(name)
            if name:
                found.extend([name] * count)
    return found


def singular_being(name: str) -> str:
    """Turn a counted plural, such as stylish bums, back into one name."""
    low = name.lower()
    if low.endswith("ies") and len(name) > 3:
        return name[:-3] + "y"
    if low.endswith("s") and not low.endswith("ss"):
        return name[:-1]
    return name


def named_character(name: str, room: str = "") -> bool:
    """True when the room introduces this being by a proper name, not A/An."""
    here = room if room else latest_room(console())
    want = clean_being(name).lower()
    if not want:
        return False
    blob = " ".join(after_exits(here).split())
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            raw = strip_map(part.strip())
            if not raw:
                continue
            low = raw.lower()
            for word in COUNTS:
                if low.startswith(word + " "):
                    raw = raw[len(word):].strip()
                    low = raw.lower()
                    break
            cleaned = clean_being(raw)
            if cleaned.lower() != want:
                continue
            return not re.match(r"^(?:a|an)\s+", low)
    return False


def iai_prey(name: str) -> bool:
    """Rats, cats, crows, pigeons, cockroaches, frogs, crabs, seagulls, and small dogs."""
    low = name.lower()
    if re.search(r"\b(?:rats?|cats?|crows?|pigeons?|cockroach(?:es)?|frogs?|crabs?|seagulls?)\b", low):
        return True
    return bool(re.search(r"\bsmall\b", low) and re.search(r"\bdogs?\b", low))


PEST_FILE = ROOT / "pests.txt"


def extra_pest_words() -> set[str]:
    """NPC classes added after a one-shot kill."""
    if not PEST_FILE.exists():
        return set()
    return {
        line.strip().lower()
        for line in PEST_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def pest_class(name: str) -> str:
    """Class word for an NPC, such as child from 'quiet child'."""
    words = re.findall(r"[a-z]+", (name or "").lower())
    return words[-1] if words else ""


def add_pest_class(name: str) -> None:
    """One-shot people stay valid targets. Do not add their class to pests.txt."""
    return


def one_shot_kill(chunk: str) -> bool:
    """True when the opening attack killed the target before any later attack."""
    low = plain(chunk).lower()
    kill = low.find("you kill")
    if kill < 0:
        return False
    before = low[:kill]
    if "iai " not in before and "clubiai" not in before:
        return False
    return not re.search(
        r">> '(?:slice|smash|pierce|feint|crush|shove|trip|behead|impale|riposte|slash)\b",
        before,
    )


def ignored_pest(name: str) -> bool:
    """Instant-kill pests. Leave them, and do not let them block a lone target."""
    low = name.lower()
    # A dwarf bodyguard is still a bodyguard. The pest word must not hide them.
    if re.search(r"\bbodyguards?\b", low):
        return False
    if re.search(r"\b(?:rats?|cats?|kittens?|crows?|pigeons?|cockroach(?:es)?|frogs?|dogs?|terriers?|crabs?|seagulls?|thrush(?:es)?|horses?|dobin)\b", low):
        return True
    return any(re.search(rf"\b{re.escape(word)}\b", low) for word in extra_pest_words())


def target_phrase(full: str, names: list[str]) -> str:
    """Last word, unless another NPC in the room shares it."""
    words = full.lower().split()
    last = words[-1].strip(".") if words else ""
    same = 0
    for name in names:
        parts = name.lower().split()
        if parts and parts[-1].strip(".") == last:
            same += 1
    if same > 1:
        return " ".join(words).strip(".")
    return last


def fight_candidates(room: str) -> list[str]:
    """Non-pest NPCs still in the room. A repeated line is one NPC."""
    kept = []
    blob = " ".join(after_exits(room).split())
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip()
            if not name:
                continue
            count = 1
            low = name.lower()
            for word, number in COUNTS.items():
                if low.startswith(word + " "):
                    count = number
                    name = name[len(word):].strip()
                    break
            name = clean_being(name)
            # "standing here and a cat" leaves a stray "here" between the two beings.
            if not name or name.lower() == "here" or ignored_pest(name):
                continue
            for _ in range(count):
                kept.append(name)
    uniq = []
    seen = set()
    for name in kept:
        key = name.lower()
        if key in seen and not re.search(r"\b(?:watch(?:man|men)|guards?|soldiers?|captains?|bodyguards?)\b", key):
            continue
        seen.add(key)
        uniq.append(name)
    return uniq


# Dorfl and Carrot are watchmen. Sergeant Detritus is a guard too, and a
# fight in front of any of them is a fight in front of the Watch.
WATCH_PRESENT = re.compile(
    r"\b(?:watch(?:man|men)|constables?|guards?|soldiers?|captains?|"
    r"sergeants?|corporals?|dorfl|carrot|detritus)\b"
)


def watchman_present(room: str = "") -> bool:
    """True when a watchman or guard is in the current room. Prey stays alive then."""
    here = room if room else latest_room(console())
    # A long console slice can still hold an earlier room. Keep only this room.
    if ">> " in here or len(here) > 4000:
        here = latest_room(here if ">> " in here else console())
    blob = " ".join(after_exits(here).split()).lower()
    if WATCH_PRESENT.search(blob):
        return True
    return any(WATCH_PRESENT.search(name.lower()) for name in beings(here))


def prey_id(name: str) -> str:
    low = name.lower()
    for word, ident in (
        ("cockroach", "cockroach"),
        ("pigeon", "pigeon"),
        ("crow", "crow"),
        ("rat", "rat"),
        ("cat", "cat"),
        ("frog", "frog"),
        ("dog", "dog"),
        ("crab", "crab"),
        ("seagull", "seagull"),
    ):
        if re.search(rf"\b{word}s?\b", low):
            return ident
    last = name.split()[-1].lower().strip(".")
    ident = PREY_ID.get(last, last)
    if ident in NEVER_TARGET:
        return ""
    return ident


def living_ids(room: str) -> list[str]:
    """Lone people after the exit line. The same line printed twice is one person."""
    found = []
    blob = " ".join(after_exits(room).split())
    for match in re.finditer(
        rf"(?:^|[,;.] |\band )(?:[^A-Za-z]+)?(?:A|An)\s+({_BEING_NAME})\s+is\s+(?:{POSTURE})\b",
        blob,
        re.I,
    ):
        name = clean_being(match.group(1).strip())
        if not name or ignored_pest(name):
            continue
        if " and " in name.lower() or "," in name:
            return []
        if name.lower() not in [item.lower() for item in found]:
            found.append(name)
    return found


def floor_items(room: str) -> list[str]:
    """Items listed after the exit line only. One name, once."""
    text = plain(room)
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return []
    tail = text[at:]
    cut = tail.find(">>")
    if cut >= 0:
        tail = tail[:cut]
    blob = " ".join(tail.splitlines())
    names = []
    patterns = (
        r"There (?:is|are) (?:a |an |some )?(.+?) here",
        r"(?:A |An |Some )(.+?) (?:is|are) on the ground",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, blob, re.I):
            name = match.group(1).strip().rstrip(".")
            low = name.lower()
            if any(word in low for word in FLOOR_SKIP):
                continue
            if any(word in low for word in HARD):
                continue
            if name not in names:
                names.append(name)
    return names


_SHOP_REFUSE = None


def loot_key(name: str) -> str:
    """Carried corpse loot, without the count or pair words."""
    key = " ".join(name.lower().strip().rstrip(".").split())
    key = re.sub(
        r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
        "",
        key,
    )
    key = re.sub(r"^(?:pairs of|pair of|suits of|suit of)\s+", "", key)
    return key


def refuse_forms(name: str) -> set[str]:
    """Singular and plural keys for one refused item name."""
    key = loot_key(name)
    forms = {key} if key else set()
    if not key:
        return forms
    if key.endswith("ies") and len(key) > 4:
        forms.add(key[:-3] + "y")
    elif key.endswith(("ses", "xes", "zes", "ches", "shes")):
        forms.add(key[:-2])
    elif key.endswith("s") and not key.endswith("ss"):
        forms.add(key[:-1])
    else:
        forms.add(key + "s")
    return forms


def _refuse_keys(items: list[str]) -> set[str]:
    keys: set[str] = set()
    for item in items:
        keys |= refuse_forms(item)
    return keys


def shop_refused(name: str) -> bool:
    """True when a general store has refused this item name."""
    global _SHOP_REFUSE
    if _SHOP_REFUSE is None:
        try:
            import disc_db
            _SHOP_REFUSE = _refuse_keys(disc_db.load_shop_refuse())
        except Exception:
            _SHOP_REFUSE = set()
    return bool(refuse_forms(name) & _SHOP_REFUSE)


SHOP_SAID_NO = (
    "not worth enough",
    "no value",
    "can not be sold",
    "cannot be sold",
)


def refused_in_reply(text: str) -> list[str]:
    """Item names a shop refused in one sell reply."""
    blob = plain(text)
    found = []
    for match in re.finditer(
        r"(?:the|a|an)\s+(.+?)\s+(?:is|are)\s+(?:not worth enough|of no value|not worth)",
        blob,
        re.I,
    ):
        found.append(loot_key(match.group(1)))
    for match in re.finditer(
        r"(?:the|a|an)\s+(.+?)\s+(?:can not|cannot) be sold",
        blob,
        re.I,
    ):
        found.append(loot_key(match.group(1)))
    return [name for name in found if name]


def remember_refuse(name: str, reply: str = "") -> None:
    """Save a general-store refusal so later loot drops that item."""
    global _SHOP_REFUSE
    names = [loot_key(name)] if name else []
    names.extend(refused_in_reply(reply))
    try:
        import disc_db
    except Exception:
        disc_db = None
    for item in names:
        if not item:
            continue
        if disc_db is not None:
            try:
                disc_db.add_shop_refuse(
                    item,
                    notes="Refused by a general store. Drop corpse loot of this name.",
                )
            except Exception:
                pass
        if _SHOP_REFUSE is None:
            _SHOP_REFUSE = set()
        _SHOP_REFUSE |= refuse_forms(item)


def is_junk(name: str) -> bool:
    """Unsaleable trash is dropped. Clothes, shoes, knives, and jewellery go in the backpack."""
    low = name.lower()
    if any(word in low for word in ("small knife", "soft leather shoes")):
        return True
    if any(word in low for word in SELL_KIND):
        return False
    if any(word in low for word in ("lantern", "yellow bottle", "torch", "sabre", "scabbard", "slip of paper", "gold ring", "pink bottle", "silver necklace")):
        return False
    if any(word in low for word in KEEP):
        return False
    trash = ("cudgel", "motley", "begging", "stick", "satchel", "post bag", "licence", "wellie", "ketchup", "helmet")
    return any(word in low for word in trash)


_TRASH_KEYS: set[str] | None = None
_TRASH_LISTS: list[tuple[str, list[str]]] | None = None
_TRASH_MAX: dict | None = None
TRASH_MAX_PATH = ROOT / "trashloot-max.json"


def trash_nicknames() -> list[str]:
    """trashloot and the overflow nicknames up to the recorded current number.

    Loot uses the saved number only. It does not read the nickname expansions.
    """
    last = _TRASH_DROP_LAST
    if last < 2:
        try:
            saved = json.loads(TRASH_MAX_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            saved = {}
        last = trash_nick_number(str(saved.get("nick") or "trashloot2"))
    return ["trashloot"] + [f"trashloot{n}" for n in range(2, last + 1)]


def is_trashloot_name(name: str) -> bool:
    """True when the carried name is on the recorded trashloot names.

    Loot does not query nickname expansions. The recorded list is updated
    only when a general store refuses an item.
    """
    key = loot_key(name)
    if not key:
        return False
    try:
        saved = json.loads(TRASH_MAX_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        saved = {}
    names = [loot_key(str(item)) for item in (saved.get("names") or [])]
    if key in names:
        return True
    return any(part and part in key for part in names if part)


def item_cmd_name(name: str) -> str:
    """'worn' is a MUD keyword. Use 'cotton trousers', not 'worn cotton trousers'."""
    return re.sub(r"^worn\s+", "", name, flags=re.I)


def dropped_ok(text: str) -> bool:
    return "you drop" in text.lower()


def bury_dropped() -> None:
    """Clear dropped floor items. Send bury all only once."""
    send("bury all", timeout=20)


def pack(name: str) -> None:
    label = item_cmd_name(name)
    got = send(f"get {label}").lower()
    if "cannot find" in got or "no match" in got or "what?" in got:
        return
    if shop_refused(name) or is_junk(name):
        dropped_ok(send(f"drop {label}"))
        return
    if gold_thing_name(name):
        stow_gold_things()
        return
    send(f"put {label} in bp")


def loot_blocked() -> bool:
    """Loot and sales wait until combat is over."""
    # The full console is tens of megabytes. Lowercasing it made a sale sit
    # idle before the first inventory command.
    text = console_tail()
    if fight_bail_now():
        status("bail, not handling loot")
        return True
    if still_fighting(text) or combat_after_kill(text[-5000:]):
        status("still fighting, not handling loot")
        return True
    return False


def fled_weapons_out() -> bool:
    tail = console()[-4000:].lower()
    return tail.rfind("your feet run away") > tail.rfind("you kill")


_club_away_depth = 0


def club_held() -> bool:
    text = plain(console_tail()).lower()
    drawn = text.rfind("you draw a klatchian steel club")
    away = max(
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("takes a klatchian steel club"),
    )
    return drawn > away


def sabre_held() -> bool:
    text = plain(console_tail()).lower()
    drawn = max(
        text.rfind("you draw a cavalry sabre"),
        text.rfind("you draw the cavalry sabre"),
        text.rfind("you draw a sabre"),
        text.rfind("you draw the sabre"),
        # kill can bring the sabre out with no separate draw line.
        text.rfind("with your cavalry sabre"),
        text.rfind("with the cavalry sabre"),
        text.rfind("with your sabre"),
    )
    away = max(
        text.rfind("you sheathe the cavalry sabre"),
        text.rfind("you sheathe a cavalry sabre"),
        text.rfind("you sheathe the sabre"),
        text.rfind("you sheathe a sabre"),
        text.rfind("you sheathe one of the cavalry sabres"),
        text.rfind("takes a cavalry sabre"),
        text.rfind("takes a sabre"),
    )
    return drawn > away


def club_in_left() -> bool:
    text = plain(console_tail()).lower()
    left = text.rfind("klatchian steel club from a belt loop into your left hand")
    other = max(
        text.rfind("klatchian steel club from a belt loop into your right hand"),
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("takes a klatchian steel club"),
    )
    return left > other


def draw_club_left() -> None:
    """Draw the club into the left hand."""
    if club_missing():
        status("club missing")
        return
    if club_in_left():
        return
    send("draw club into left hand")
    status("club drawn into left hand")


def draw_for_combat() -> None:
    """If combat is already underway, draw any weapon that is still sheathed."""
    if not still_fighting(console_tail()):
        return
    if not club_held() and not club_missing():
        draw_club_left()
        status("drew club for combat")
    if not sabre_held():
        # A failed draw means the sabre is already held or not sheathed.
        # Repeating it never draws the sabre and stalls the fight.
        text = plain(console_tail()).lower()
        failed = text.rfind('don\'t have any sheathed weapons or shields matching "sabre"')
        sheathed = max(
            text.rfind("you sheathe the cavalry sabre"),
            text.rfind("you sheathe a cavalry sabre"),
            text.rfind("you sheathe the sabre"),
            text.rfind("you sheathe a sabre"),
            text.rfind("you sheathe one of the cavalry sabres"),
        )
        if failed > sheathed:
            return
        send("draw sabre")
        status("drew sabre for combat")


def club_missing() -> bool:
    """True after the club is taken and before it is drawn, gotten, or sheathed again."""
    text = plain(console_tail()).lower()
    taken = max(
        text.rfind("takes a klatchian steel club from you"),
        text.rfind('don\'t have any sheathed weapons or shields matching "club"'),
    )
    back = max(
        text.rfind("you draw a klatchian steel club"),
        text.rfind("you draw the klatchian steel club"),
        text.rfind("you get a klatchian steel club"),
        text.rfind("you get the klatchian steel club"),
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("the belt loop contains: a klatchian steel club"),
        text.rfind("the klatchian steel club is in the belt loop"),
    )
    return taken > back


def club_away() -> None:
    """Sheathe the sabre and club with sh before loot or a sale."""
    global _club_away_depth
    if loot_blocked():
        return
    if _club_away_depth == 0 and (club_held() or sabre_held()):
        wait_out_of_combat()
        send("sh", timeout=20)
        status("sh before loot")
    _club_away_depth += 1


def club_done() -> None:
    """Leave the club sheathed after loot or a sale."""
    global _club_away_depth
    if _club_away_depth > 0:
        _club_away_depth -= 1


def club_sheathe() -> None:
    """Sheathe the club after a kill, or after a fight that never started."""
    if fled_weapons_out():
        return
    wait_out_of_combat()
    if club_held():
        send("sheathe club")
        status("club sheathed")


def club_ready() -> None:
    """Draw the club to start a fight. Keep it sheathed while walking."""
    if _club_away_depth:
        return
    if still_fighting(console_tail()) or fled_weapons_out():
        return
    if club_held() or club_missing():
        if club_missing():
            status("club missing")
        return
    draw_club_left()
    status("club ready")


def with_club_away(work):
    if loot_blocked():
        return None
    club_away()
    try:
        return work()
    finally:
        club_done()


def room_body(room: str) -> str:
    """Room description before the exit line, without map glyphs or weather."""
    text = plain(room)
    last = -1
    for token in [f">> {step!r}" for step in DIRS] + [">> 'look'"]:
        found = text.rfind(token)
        if found > last:
            last = found
    if last >= 0:
        newline = text.find("\n", last)
        text = text[newline + 1:] if newline >= 0 else text
    at = text.lower().rfind("obvious exit")
    body = text[:at] if at >= 0 else text
    body = re.sub(r"[|$\\/\-+*^@&%#~=<>0-9]", " ", body)
    lines = []
    for line in body.splitlines():
        low = " ".join(line.split()).lower()
        if not low:
            continue
        if low.startswith("the land is lit up"):
            continue
        if low.startswith("it is a ") and ("night" in low or "day" in low or "morning" in low):
            continue
        if "puffy clouds" in low or "no wind" in low:
            continue
        lines.append(" ".join(line.split()))
    return " ".join(lines)


def moonlit(room: str) -> bool:
    """The land lit by the moon means the room is outside."""
    text = plain(room).lower()
    return "land is lit" in text and "moon" in text


def outdoors(room: str) -> bool:
    """Open sky or outdoor weather means the room is outside."""
    # Weather wraps, so "almost no wind" can arrive as "almost no" then "wind".
    text = " ".join(plain(room).lower().split())
    return any(
        phrase in text
        for phrase in (
            "clear sky",
            "puffy clouds",
            "cirrus clouds",
            "no wind",
            "land is lit",
            "summer's evening",
            "summer's afternoon",
            "summer's day",
            "summer's morning",
            "summer's night",
            "winter's evening",
            "winter's afternoon",
            "winter's day",
            "winter's morning",
            "winter's night",
            "spring's evening",
            "spring's afternoon",
            "spring's day",
            "spring's morning",
            "spring's night",
            "autumn's evening",
            "autumn's afternoon",
            "autumn's day",
            "autumn's morning",
            "autumn's night",
        )
    )


# Keypad hunt planning considers in every room. The user walks only outside.
_fight_anywhere = False


@contextmanager
def fight_anywhere():
    """Allow consider and fight in every room for keypad hunt planning."""
    global _fight_anywhere
    previous = _fight_anywhere
    _fight_anywhere = True
    try:
        yield
    finally:
        _fight_anywhere = previous


def can_fight(room: str) -> bool:
    """Fight on streets, marketplaces, and other outdoor rooms. Not indoors."""
    if _fight_anywhere:
        return True
    if in_shop(room):
        return False
    return moonlit(room) or outdoors(room) or on_street(room) or on_marketplace(room)


def on_marketplace(room: str) -> bool:
    """True in an outdoor marketplace. Shops, stalls, and streets that only mention one stay out."""
    body = room_body(room).lower()
    if not body or "it's dark here" in body or "it is dark here" in body:
        return "marketplace" in plain(room).lower() and "it's dark here" not in plain(room).lower()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", body) if part.strip()]
    first = sentences[0] if sentences else body
    place = next((part for part in sentences if part.startswith("this is ")), first)
    if "marketplace" not in place:
        return False
    indoor = (
        "shop", "store", "stall", "counter", "classroom", "institute",
        "house", "foyer", "pagoda", "pub", "tavern", "vault",
    )
    indoor_at = _first_word_at(place, indoor)
    market_at = place.find("marketplace")
    if indoor_at is not None and indoor_at < market_at:
        return False
    return True


def on_street(room: str) -> bool:
    """True only on a street or other named public way. Markets and interiors are not streets."""
    body = room_body(room).lower()
    if not body or "it's dark here" in body or "it is dark here" in body:
        return False
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", body) if part.strip()]
    first = sentences[0] if sentences else body
    if first.startswith("this is the entrance") or first.startswith("this is a room"):
        return False
    # Arrival lines such as "You move into the bustle and noise of the market"
    # come before the place sentence. Classify from the first "this is" sentence.
    place = next((part for part in sentences if part.startswith("this is ")), first)
    if place.startswith("this is the entrance") or place.startswith("this is a room"):
        return False
    street_at = _first_word_at(place, STREET_WORDS)
    off_at = _first_word_at(place, OFF_STREET)
    # "This is a quaint store on Filigree Street" is a shop. "This is Tuna Walk
    # beside the fish markets" is still the walk.
    if place.startswith("this is ") and off_at is not None and (street_at is None or off_at < street_at):
        return False
    if street_at is not None and "entrance to" not in place:
        return True
    return any(re.search(rf"\b{word}\b", body) for word in STREET_WORDS)


def _first_word_at(text: str, words: tuple[str, ...]) -> int | None:
    found = []
    for word in words:
        match = re.search(rf"\b{re.escape(word)}\b", text)
        if match:
            found.append(match.start())
    return min(found) if found else None


def in_shop(room: str) -> bool:
    """True inside a shop. A street that only mentions a shop is not inside."""
    text = plain(room).lower()
    at = text.rfind("obvious exit")
    body = text[:at] if at >= 0 else text
    if "counter" in body:
        return True
    if "outside" in body:
        return False
    shopish = any(
        word in body
        for word in (
            "quaint store",
            "general store",
            "general shop",
            "second-hand",
            "second hand",
            "shoppe",
        )
    )
    return shopish and len(exits_of(room)) == 1


def loot_floor(room: str) -> None:
    if loot_blocked():
        return
    if in_shop(room):
        status("skip street loot in shop")
        return
    if not floor_items(room):
        return

    def work() -> None:
        dropped = False
        for name in floor_items(room):
            before = len(console())
            pack(name)
            if "you drop" in console()[before:].lower():
                dropped = True
        if dropped:
            bury_dropped()

    with_club_away(work)


PRECIOUS_SKIP = ("note", "juggling", "pole", "sign", "poster")


def precious_floor(room: str) -> list[str]:
    """Silver and gold items listed on the ground after the exit line."""
    blob = " ".join(after_exits(room).split())
    found = []
    for match in re.finditer(r"(.+?) (?:is|are) on the (?:ground|floor)\b", blob, re.I):
        clause = match.group(1)
        here = re.search(r"\bhere and (.+)$", clause, re.I)
        if here:
            clause = here.group(1)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip().rstrip(".")
            name = re.sub(r"^(?:a|an|some|the)\s+", "", name, flags=re.I)
            name = re.sub(
                r"^(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+",
                "",
                name,
                flags=re.I,
            )
            name = re.sub(r"^(?:pairs of|pair of)\s+", "", name, flags=re.I)
            low = name.lower()
            if not re.search(r"\b(?:silver|gold)\b", low):
                continue
            if any(word in low for word in PRECIOUS_SKIP):
                continue
            if name and name.lower() not in [item.lower() for item in found]:
                found.append(name)
    return found


def gold_ring_name(name: str) -> bool:
    """A gold ring, not a gold-bound chest or the worn yellow stone ring."""
    low = name.lower()
    return "gold" in low and "ring" in low and "gold-bound" not in low and "gold bound" not in low


def gold_thing_name(name: str) -> bool:
    """A gold item. Gold-bound chests are not gold things."""
    low = name.lower()
    return "gold" in low and "gold-bound" not in low and "gold bound" not in low


def wear_gold_rings() -> None:
    """Wear carried gold rings. Pack any the fingers will not take."""
    for _ in range(12):
        send("inv", timeout=20)
        time.sleep(0.3)
        text = console()
        at = text.rfind(">> 'inv'")
        fresh = text[at:] if at >= 0 else ""
        rings = [name for name in carried_items(fresh) if gold_ring_name(name)]
        if not rings:
            return
        label = item_cmd_name(rings[0])
        reply = send(f"wear {label}", timeout=20).lower()
        if any(bad in reply for bad in ("cannot", "can't", "what?", "no match", "not wearing")):
            stow_gold_things()
            return
        if "you " not in reply:
            stow_gold_things()
            return


def stow_gold_things() -> None:
    """Put gold things in the satchel. Do not leave them in the backpack or pouch."""
    send("get gold things from bp", timeout=20)
    send("get gold things from pouch", timeout=20)
    reply = send("put gold things in sa", timeout=20).lower()
    if "closed" in reply:
        send("open sa", timeout=20)
        reply = send("put gold things in sa", timeout=20).lower()
    if "you put" in reply or "cannot find" in reply or "no match" in reply:
        return
    status("satchel missed gold things")


def stow_gold_rings() -> None:
    """Put carried gold rings in the satchel."""
    stow_gold_things()


def loot_precious(room: str) -> None:
    """Pick up ground silver and gold. Gold things go in the satchel."""
    if loot_blocked():
        return
    if in_shop(room):
        status("skip street loot in shop")
        return
    names = precious_floor(room)
    if not names:
        return

    def work() -> None:
        dropped = False
        for name in names:
            label = item_cmd_name(name)
            before = len(console())
            got = send(f"get {label}", timeout=20).lower()
            if "cannot find" in got or "no match" in got or "what?" in got:
                continue
            if gold_thing_name(label):
                stow_gold_things()
            else:
                send(f"put {label} in bp")
            if "you drop" in console()[before:].lower():
                dropped = True
            status(f"loot {label}")
        if dropped:
            bury_dropped()

    with_club_away(work)


def carried_items(text: str) -> list[str]:
    """Names on the inventory Carrying line. Held and worn gear are not listed there."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("carrying:")
    if at < 0:
        return []
    blob = blob[at:].split(":", 1)[1]
    stop = len(blob)
    for marker in ("your purse", "\n>", "\n>>"):
        hit = blob.lower().find(marker)
        if hit >= 0:
            stop = min(stop, hit)
    blob = " ".join(blob[:stop].split())
    if not blob or blob.lower().startswith("nothing"):
        return []
    blob = blob.replace(" and ", ", ")
    names = []
    for part in blob.split(","):
        name = part.strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
            "",
            name,
            flags=re.I,
        )
        name = re.sub(r"^(?:pairs of|pair of|suits of|suit of)\s+", "", name, flags=re.I)
        if name and name.lower() not in [item.lower() for item in names]:
            names.append(name)
    return names


def pack_carried() -> None:
    """Pack only the Carrying line of the inv just taken. Holding and Wearing stay put."""
    if loot_blocked():
        return
    if _club_away_depth == 0:
        with_club_away(_pack_carried_now)
        return
    _pack_carried_now()


def _pack_carried_now() -> None:
    send("inv", timeout=20)
    time.sleep(0.4)
    text = console()
    at = text.rfind(">> 'inv'")
    fresh = text[at:] if at >= 0 else ""
    dropped = False
    for name in carried_items(fresh):
        if "lantern" in name.lower():
            continue
        # General-store refusals stay on the ground. They are not packed.
        label = item_cmd_name(name)
        if shop_refused(name) or is_junk(name):
            if dropped_ok(send(f"drop {label}")):
                dropped = True
            continue
        if gold_thing_name(name):
            stow_gold_things()
            continue
        send(f"put {label} in bp")
    stow_gold_things()
    if dropped:
        bury_dropped()


def opener_reply() -> str:
    """Text after the latest clubiai echo. Older failures stay out of this slice."""
    text = console_tail()
    at = text.lower().rfind(">> 'clubiai ")
    if at < 0:
        at = text.lower().rfind('>> "clubiai ')
    if at < 0:
        return ""
    return text[at:]


def iai_started(chunk: str) -> bool:
    """True when iai actually opened combat or already killed the target."""
    low = chunk.lower()
    if "can't muster the energy" in low or "cannot muster the energy" in low:
        return False
    if "you kill" in low or "deals the death blow" in low:
        return True
    if (
        "you draw the sabre" in low
        or "you draw the cavalry sabre" in low
        or "sweeping slash" in low
    ):
        return True
    return still_fighting(chunk)


def room_with_exits(room: str = "") -> str:
    """Use printed room text. A consider reply has no exits, so keep the last room."""
    if room and "obvious exit" in plain(room).lower():
        return room
    text = console_tail()
    found = latest_room(text)
    if "obvious exit" in plain(found).lower():
        return found
    low = plain(text).lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return found
    start = max(0, at - 1800)
    return plain(text)[start:]


def priest_target(idword: str, room: str = "") -> bool:
    """True when this id names a priest or other religious person.

    clubiai uses the last word, so holy man is attacked as man. The full
    room name is what must be checked. Street of Small Gods is included.
    """
    want = idword.lower().strip(".")
    if not want:
        return False
    here = room if room else latest_room(console())
    names = beings(here) or fight_candidates(here)
    for name in names:
        low = name.lower()
        if want not in low.split() and not low.endswith(want):
            continue
        if hard_name(low):
            return True
        if any(mark in low for mark in ("kess", " of sek", " of gufnork", " of io", "blind io", " of offler", "pietistic", "pietist")):
            return True
    return hard_name(want)


SCORE_VITALS = re.compile(
    r"You have (\d+) \((\d+)\) hit points, (\d+) \((\d+)\) guild points",
    re.I,
)


def score_vitals(text: str) -> tuple[int, int, int, int] | None:
    """HP, max HP, GP, and max GP from the latest score reply."""
    hits = list(SCORE_VITALS.finditer(plain(text)))
    if not hits:
        return None
    hit = hits[-1]
    return int(hit.group(1)), int(hit.group(2)), int(hit.group(3)), int(hit.group(4))


def latest_gp(text: str) -> int | None:
    """Guild points from the latest score line or combat Hp line."""
    low = plain(text).lower()
    hp_at = low.rfind("gp:")
    score_at = low.rfind("guild points")
    if hp_at < 0 and score_at < 0:
        return None
    if hp_at > score_at:
        match = re.search(r"gp:\s*(\d+)\s*\((\d+)\)", low[hp_at:])
        return int(match.group(1)) if match else None
    vitals = score_vitals(text)
    return vitals[2] if vitals else None


def wait_for_gp(minimum: int = 80) -> tuple[int, int, int, int] | None:
    """Use the guild points already printed. Score only when those are short."""
    known = latest_gp(console_tail())
    if known is not None and known >= minimum:
        status(f"gp {known} ready")
        return None
    while True:
        chunk = send("score")
        vitals = score_vitals(chunk) or score_vitals(console_tail())
        if not vitals:
            status("score missed")
            time.sleep(5)
            continue
        hp, hp_max, gp, gp_max = vitals
        status(f"score hp {hp}/{hp_max} gp {gp}/{gp_max}")
        if gp >= minimum:
            return vitals
        status(f"gp {gp} under {minimum}, wait 5")
        time.sleep(5)


def start_fight(idword: str, room: str = "") -> str:
    """Draw the club into the left hand, warcry, then iai with the sheathed sabre."""
    if idword.lower().strip(".") in NEVER_TARGET:
        status(f"skip {idword}")
        return ""
    if priest_target(idword, room):
        status(f"skip priest {idword}")
        return ""
    # Do not look after consider. Use the room text from entering the room.
    room = room_with_exits(room)
    armed_room = room
    if not can_fight(room):
        status("skip indoors")
        return ""
    if watchman_present():
        status("skip watchman present")
        return ""
    if ignored_pest(idword):
        status(f"skip {idword}")
        return ""
    room = latest_room(console_tail())
    if any(named_character(name, room) and idword in name.lower() for name in beings(room)):
        status(f"skip {idword}")
        return ""
    arm_protectees(idword, armed_room)
    if in_shop(room) and not any(
        iai_prey(name) and idword in name.lower() for name in beings(room)
    ):
        status("skip shopkeeper")
        return ""
    chunk = ""
    for _ in range(10):
        # iai draws the sabre itself. A sabre already in hand must be sheathed first.
        if sabre_held():
            send("sheathe sabre")
            status("sabre sheathed for iai")
        # Score first so the minimap vitals are current, and hold the attack
        # until fighting guild points are at least 100.
        wait_for_gp(80)
        # clubiai runs the draw, warcry, and iai as one alias.
        chunk = send(f"clubiai {idword}")
        status("warcry")
        # The opener can finish after the first prompt. Judge only this reply,
        # not the long tail, which still holds older failure lines.
        live = opener_reply()
        if live and (iai_started(live) or fight_won(live)):
            chunk = live
        low = chunk.lower()
        if (
            "syntax" in low
            or "what?" in low
            or "cannot find any living" in low
            or "sheathed weapons" in low
        ):
            status("iai failed")
            club_sheathe()
            return chunk
        # iai needs the sabre sheathed. A drawn sabre replies Cannot find "sabre".
        if 'cannot find "sabre"' in low or "cannot find 'sabre'" in low:
            send("sheathe sabre")
            status("sabre sheathed for iai")
            continue
        if iai_started(chunk) or fight_won(chunk):
            return chunk
        if "you cannot attack" in low:
            status(f"skip {idword}")
            club_sheathe()
            return chunk
        # Combat may already be underway even when the opener reply returned early.
        live = opener_reply()
        if live and (iai_started(live) or fight_won(live)):
            return live
        # Out of guild points: iai can print without starting the fight.
        status("iai no combat, wait 30")
        time.sleep(30)
        send("look")
        room = latest_room(console())
        names = " ".join(beings(room)).lower()
        if idword not in names:
            status(f"left {idword}")
            club_sheathe()
            return chunk
    status("iai no combat")
    club_sheathe()
    return chunk


def combat_activity(text: str) -> bool:
    """True when this text contains a combat message."""
    low = plain(text).lower()
    # " at you" also matches room text such as mercenaries throwing knives at you.
    if "hp:" in low or "you kill" in low:
        return True
    if DAMAGE_TO_US.search(low):
        return True
    prepare = low.rfind("you prepare")
    while prepare >= 0 and low.startswith("you prepare to shout", prepare):
        prepare = low.rfind("you prepare", 0, prepare)
    return prepare >= 0


def wait_out_of_combat() -> None:
    """Hold sh until nobody is present, or combat messages have stopped for 10s."""
    quiet_since = time.time()
    seen = len(console())
    checked_room = False
    while True:
        text = console()
        if len(text) > seen:
            fresh = text[seen:]
            seen = len(text)
            if combat_activity(fresh):
                quiet_since = time.time()
                checked_room = False
                if not club_held() and not club_missing():
                    draw_club_left()
                if not sabre_held():
                    send("draw sabre")
        quiet = time.time() - quiet_since
        if quiet >= 2:
            status("out of combat: 2s quiet")
            return
        if not checked_room and quiet >= 1.2:
            checked_room = True
            # Do not look. The move text and the kill line are already on the console.
            room = latest_room(console())
            newer = console()[seen:]
            if combat_activity(newer):
                quiet_since = time.time()
                checked_room = False
                seen = len(console())
                if not club_held() and not club_missing():
                    draw_club_left()
                if not sabre_held():
                    send("draw sabre")
            elif fight_won(console()[-2500:]):
                status("out of combat: kill already printed")
                return
        time.sleep(0.25)


def sheathe_sabres() -> None:
    # A wimpy flee leaves both weapons out. Sheathing is what let the thief catch up.
    if fled_weapons_out():
        status("fled, weapons stay out")
        return
    wait_out_of_combat()
    if fled_weapons_out():
        status("fled, weapons stay out")
        return
    send("sh", timeout=20)
    status("sh")


def sheathe_cutlasses() -> None:
    """Old name kept for hunt scripts. Sheathes the sabre and the club."""
    sheathe_sabres()


def inventory_listing() -> str:
    """Inventory text after the latest inv, waiting until the carrying block arrives."""
    listing = send("inv", timeout=25)
    if "you are" in plain(listing).lower():
        return listing
    deadline = time.time() + 8
    while time.time() < deadline:
        text = console()
        at = text.rfind(">> 'inv'")
        fresh = text[at:] if at >= 0 else ""
        if "you are" in plain(fresh).lower():
            return fresh
        time.sleep(0.2)
    listing = send("inv", timeout=25)
    return listing


def loot_mount_wanted() -> bool:
    """True when the Loot page Mount box is ticked, so the horse is in use."""
    try:
        data = json.loads((ROOT / "reset-steps.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(isinstance(data, dict) and data.get("sell_mount"))


def horse_gear(name: str) -> bool:
    """Saddlebag kit that must stay on the horse and must not be sold."""
    low = (name or "").lower()
    return "sack" in low or "towel" in low or "grooming kit" in low or low.endswith(" kit")


def saddlebag_stacks(text: str) -> list[tuple[int, bool, str]]:
    """Return (count, is_pair, name) from the latest saddlebag listing."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("full with:")
    if at < 0:
        at = low.rfind("contains:")
    if at < 0:
        return []
    return backpack_stacks(blob[at:])


_TRASH_DROP_LAST = 0


def remember_trash_drop_last(body: str) -> None:
    """Remember the highest trashloot number already named by the loot alias."""
    global _TRASH_DROP_LAST
    found = [int(num) for num in re.findall(r"trashloot(\d+)", body or "")]
    if found:
        _TRASH_DROP_LAST = max(found)


def clean_loot_alias() -> None:
    """Keep take and pack steps. Stash and drop happen after the guild-point check."""
    body = loot_alias_body()
    remember_trash_drop_last(body)
    if not body:
        return
    kept = []
    for part in body.split(";"):
        step = part.strip()
        low = step.lower()
        if not step:
            continue
        if low.startswith("sta ") or low.startswith("stash ") or low.startswith("drop "):
            continue
        kept.append(step)
    cleaned = ";".join(kept)
    last = _TRASH_DROP_LAST
    if last < 2:
        try:
            saved = json.loads(TRASH_MAX_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            saved = {}
        last = trash_nick_number(str(saved.get("nick") or "trashloot2"))
    for number in range(2, last + 1):
        nick = f"trashloot{number}"
        if nick not in cleaned:
            marker = "from every corpse"
            at = cleaned.lower().find(marker)
            if at >= 0:
                cleaned = cleaned[:at].rstrip() + "&" + nick + " " + cleaned[at:]
            pib = "pib unkept all except "
            pib_at = cleaned.lower().find(pib)
            if pib_at >= 0 and nick not in cleaned[pib_at:]:
                cleaned = cleaned.rstrip() + "&" + nick
    if cleaned and cleaned != body:
        send("alias loot " + cleaned, timeout=20)
        status("loot alias waits to stash")


def stash_held_loot() -> None:
    """Move the holding container to the saddlebags. Only when the horse tick is on."""
    if not loot_mount_wanted():
        status("skip horse stash, mount not ticked")
        return
    # Stash costs guild points. Hold the command until more than 150 remain.
    wait_for_gp(151)
    send("sta coins&not wearing&not kept", timeout=30)
    status("stashed held loot")


def drop_held_loot() -> None:
    """Pack the backpack, stash overflow on the horse, then drop anything still held."""
    listing = inventory_listing()
    carried = carried_items(listing)
    if carried:
        send("put trinkets in sa", timeout=20)
        listing = inventory_listing()
        for name in carried_items(listing):
            if is_coin(name):
                continue
            if is_ocarina(name):
                stow_ocarina()
                continue
            if shop_refused(name):
                continue
            label = item_cmd_name(name)
            send(f"put {label} in bp", timeout=20)
    stash_held_loot()
    # After the horse stash, drop anything that did not fit in the backpack
    # or saddlebags. Kept items and coins stay.
    send("drop all except kept&coins", timeout=20)
    status("dropped leftover loot")


def finish_loot() -> None:
    """Loot, pack, stash the holding container after guild points recover, drop, then bury."""
    send("loot", timeout=60)
    drop_held_loot()
    send("bury all", timeout=20)


def loot_corpse() -> None:
    if loot_blocked():
        return

    def work() -> None:
        finish_loot()

    with_club_away(work)


def sheathe_and_loot() -> None:
    """Sheathe and loot in one tick."""
    if loot_blocked():
        return
    if fled_weapons_out():
        status("fled, weapons stay out")
        return
    wait_out_of_combat()
    send("sh", timeout=20)
    if fight_bail_now():
        status("bail after sheathe")
        return
    finish_loot()
    status("shloot")


def fresh_fight_room() -> str:
    # Use the room text already printed by the move or the kill. Look only if it is missing.
    room = latest_room(console())
    if "obvious exit" in plain(room).lower():
        return room
    room = room_with_exits(room)
    if "obvious exit" in plain(room).lower():
        return room
    send("look")
    return latest_room(console())


def finish_fight(idword: str, chunk: str):
    # start_fight returns "" on a skip. That is not a kill, so do not sheathe or loot.
    if not chunk:
        return None
    low = chunk.lower()
    if (
        "iai failed" in low
        or "syntax" in low
        or "cannot find any living" in low
        or "can't muster the energy" in low
        or "cannot muster the energy" in low
        or (not iai_started(chunk) and not fight_won(chunk))
    ):
        live = opener_reply()
        if not live or not (iai_started(live) or fight_won(live)):
            return None
        chunk = live
    chunk = wait_kill(idword, chunk)
    if chunk == "UNPROVOKED":
        return "unprovoked"
    if chunk == "BAIL":
        return "bail"
    if chunk == "LOST":
        sheathe_sabres()
        status(f"lost {idword}, sh and continue")
        return "left"
    if "your feet run away" in chunk.lower():
        return "fled"
    if still_fighting(console_tail()) or combat_after_kill(console()[-5000:]):
        status("still fighting, not handling loot")
        chunk = wait_kill(idword, chunk)
        if chunk == "UNPROVOKED":
            return "unprovoked"
        if chunk == "BAIL":
            return "bail"
        if chunk == "LOST":
            sheathe_sabres()
            status(f"lost {idword}, sh and continue")
            return "left"
        if "your feet run away" in chunk.lower():
            return "fled"
    if not fight_won(chunk):
        sheathe_sabres()
        status(f"fight ended without kill {idword}")
        return "left"
    if fight_bail_now() or still_fighting(console_tail()) or combat_after_kill(console()[-5000:]):
        status("still fighting, not handling loot")
        if fight_bail_now():
            if unprovoked_damage(console()[-8000:], idword):
                return "unprovoked"
            return "bail"
        chunk = wait_kill(idword, chunk)
        if chunk == "UNPROVOKED":
            return "unprovoked"
        if chunk == "BAIL" or fight_bail_now():
            if fight_bail_now() and unprovoked_damage(console()[-8000:], idword):
                return "unprovoked"
            return "bail"
        if not fight_won(chunk):
            sheathe_sabres()
            status(f"fight ended without kill {idword}")
            return "left"
    sheathe_and_loot()
    if fight_bail_now():
        if unprovoked_damage(console()[-8000:], idword):
            return "unprovoked"
        return "bail"
    if one_shot_kill(chunk):
        add_pest_class(idword)
    return "killed"


GUILD_WORDS = ("wizard", "witch", "priest", "warrior", "thief", "assassin")


def is_bodyguard(name: str) -> bool:
    """True when this room name is a bodyguard."""
    return re.search(r"\bbodyguards?\b", name.lower()) is not None


def bodyguards_in(names: list[str]) -> list[str]:
    """Bodyguard names from a candidate list. Two bodyguards stay two entries."""
    return [name for name in names if is_bodyguard(name)]


def bodyguard_skip(names: list[str]) -> str:
    """Skip a room with several bodyguards or any troll bodyguard."""
    guards = bodyguards_in(names)
    if any("troll" in name.lower() for name in guards):
        return "troll bodyguard"
    if len(guards) > 1:
        return "more than one bodyguard"
    return ""


def arm_protectees(idword: str, room: str) -> None:
    """Remember the protectee. Attacking the single bodyguard pulls them in."""
    global _fight_allies, _fight_guard
    names = fight_candidates(room) or beings(room)
    guards = bodyguards_in(names)
    _fight_guard = ""
    _fight_allies = []
    if len(guards) != 1 or "troll" in guards[0].lower():
        return
    guard = guards[0]
    guard_id = target_phrase(guard, names)
    want = idword.lower().strip(".")
    if want not in (guard_id.lower(), guard.lower(), guard.split()[-1].lower()):
        return
    _fight_guard = want
    for name in names:
        if is_bodyguard(name) or ignored_pest(name):
            continue
        low = name.lower()
        _fight_allies.append(low)
        last = low.split()[-1].strip(".")
        if last and last not in _fight_allies:
            _fight_allies.append(last)


def assist_risk(room: str, names: list[str]) -> str:
    """Why a fight in this room would pull another NPC in. Empty means safe."""
    low_room = plain(room).lower()
    lows = [name.lower() for name in names]
    if watchman_present(room):
        return "guard present"
    blocked = bodyguard_skip(names)
    if blocked:
        return blocked
    if any("greebo" in name for name in lows) and any(named_character(name, room) for name in names):
        return "protector present"
    guards = bodyguards_in(names)
    single_guard = len(guards) == 1 and "troll" not in guards[0].lower()
    if (
        not single_guard
        and any(named_character(name, room) for name in names)
        and any(re.search(r"\b(?:bodyguards?|guards?)\b", name) for name in lows)
    ):
        return "protector present"
    guild_hall = "guild" in low_room or "temple" in low_room
    guild_folk = [name for name in lows if any(word in name for word in GUILD_WORDS)]
    if guild_hall and len(guild_folk) >= 2:
        return "guild assist"
    if any("captain" in name for name in lows) and len(lows) > 1:
        return "captain assist"
    return ""


def fight_room(room: str) -> None:
    # Each turn, take silver and gold off the ground before fighting.
    loot_precious(room)
    if still_fighting(console_tail()):
        draw_for_combat()
    if below_70(hp_pair(console()[-5000:])):
        status("skip fight hp under 70")
        return "bail"
    if not can_fight(room):
        status("skip indoors")
        return
    # Pests are ignored. Unrelated NPCs can be fought one at a time.
    if watchman_present(room):
        status("skip watchman present")
        return
    if in_shop(room):
        status("skip shopkeeper")
        return
    ids = fight_candidates(room)
    room_ids = list(ids)
    risk = assist_risk(room, ids)
    if risk:
        status(f"skip {risk}")
        return
    guards = bodyguards_in(ids)
    # One non-troll bodyguard is considered before the person they protect.
    if len(guards) == 1 and "troll" not in guards[0].lower():
        ids = [guards[0]] + [name for name in ids if name != guards[0]]
    ended = None
    fought = 0
    seen_targets = set()
    while ids and fought < 8:
        full = ids.pop(0)
        if ignored_pest(full) or "troll" in full.lower():
            status(f"skip {full.split()[-1].lower()}")
            if is_bodyguard(full) or bodyguards_in(room_ids):
                return ended
            continue
        if named_character(full, room):
            status(f"skip {full.split()[-1].lower()}")
            if is_bodyguard(full) or bodyguards_in(room_ids):
                return ended
            continue
        last = full.split()[-1].lower().strip(".")
        idword = target_phrase(full, room_ids)
        # Scenery can parse as a lone "it", "lamp", or "signpost". Those are never targets.
        if not last or last in NEVER_TARGET or full.lower().strip() in NEVER_TARGET:
            status(f"skip {idword or full}")
            continue
        if re.search(r"\blamp\b", full.lower()):
            status("skip lamp")
            continue
        if re.search(r"\bsignposts?\b", full.lower()):
            status("skip signpost")
            continue
        # Shopkeepers are often named "shop owner". Never consider or fight them.
        # Priests on the Street of Small Gods are never targets, including
        # holy man, holy woman, and godly man. The fight id is only the last word.
        if hard_name(full) or priest_target(last, room):
            status(f"skip {idword}")
            # A bodyguard left standing still protects the dealer. Do not attack past them.
            if is_bodyguard(full) or bodyguards_in(room_ids):
                return ended
            continue
        if idword in seen_targets:
            status(f"skip repeat {idword}")
            continue
        seen_targets.add(idword)
        if in_shop(room):
            status("skip shopkeeper")
            return ended
        looked = send(f"consider {idword}")
        # Priest and priestess match "priest". Never kill them.
        if hard_name(full) or not consider_ok(looked):
            status(f"skip {idword}")
            # A bodyguard who is not an easy fight means the protectee stays too.
            if is_bodyguard(full) or bodyguards_in(room_ids):
                return ended
            continue
        ended = finish_fight(idword, start_fight(idword, room))
        fought += 1
        if ended in ("bail", "fled", "unprovoked"):
            return ended
        if fight_bail_now():
            if unprovoked_damage(console()[-8000:], _fight_pulled):
                return "unprovoked"
            return "bail"
        if ended != "killed":
            continue
        # The room text is from entry. Drop the killed NPC and keep going if the rest are safe.
        ids = [name for name in ids if name.lower() != full.lower()]
        risk = assist_risk(room, ids)
        if risk:
            status(f"skip {risk}")
            return ended
    return ended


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


def move_away(rooms: int = 5) -> None:
    """Leave a fight that must not be finished. Flee is not a command."""
    back = ""
    for _ in range(rooms):
        room = latest_room(console())
        found = exits_of(room)
        choices = [step for step in found if step != back] or found
        if not choices:
            halt(f"no exit to move away exits={found}")
        step = choices[0]
        chunk = send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower() or "locked" in chunk.lower():
            others = [item for item in choices if item != step]
            if not others:
                halt(f"blocked {step}")
            step = others[0]
            send(step)
        status(f"away {step}")
        back = BACK.get(step, "")


def one_exit_leave(room: str) -> bool:
    found = exits_of(room)
    if len(found) != 1:
        return False
    status(f"leave {found[0]}")
    send(found[0])
    return True


def act_here() -> str:
    text = console()
    if not still_fighting(since_move(text)):
        send("look")
        text = console()
    room = latest_room(text)
    if still_fighting(since_move(text)):
        draw_for_combat()
        room = latest_room(text)
        ids = living_ids(room)
        if any(hard_name(name) for name in ids):
            move_away(5)
            status("moved away")
            return "ok"
        if ids:
            ended = wait_kill(ids[0], since_move(text))
            if ended == "BAIL":
                move_away(3)
                status("left under 30")
                return "ok"
            if isinstance(ended, str) and "your feet run away" in ended.lower():
                return "ok"
            sheathe_and_loot()
        else:
            room_now = after_exits(latest_room(console())).lower()
            if "fighting" in room_now:
                while still_fighting(since_move(console())):
                    time.sleep(0.4)
        text = console()
    room = latest_room(text)
    if one_exit_leave(room):
        return "left"
    loot_floor(room)
    fight_room(latest_room(console()))
    return "ok"


def fresh_text(text: str) -> str:
    """Room text after the latest command echo."""
    at = last_echo_at(text)
    if at < 0:
        return text[-1800:]
    nl = text.find("\n", at)
    return text[nl + 1:] if nl >= 0 else text[-1800:]


def walk_to(goal: str) -> None:
    """Walk the saved shortest route to a location. Does not fight."""
    import route_graph

    send("look")
    here = ""
    for _ in range(4):
        here = route_graph.identify(plain(fresh_text(console())))
        if here:
            break
        time.sleep(0.8)
    dest = route_graph.resolve(goal)
    if not here:
        halt("this room is not saved")
    if not dest:
        halt(f"no single saved room matches {goal}")
    steps = route_graph.shortest(here, dest)
    if steps is None:
        halt(f"no linked route from {here} to {dest}")
    status(f"route {len(steps)} steps: {here} -> {dest}")
    for direction, expected in steps:
        found = exits_of(fresh_text(console()))
        if direction not in found:
            halt(f"missing {direction} exits={found}")
        chunk = send(direction)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            halt(f"blocked {direction}")
        arrived = route_graph.identify(plain(fresh_text(console())))
        status(f"{direction} -> {arrived or expected}")
    status(f"arrived {dest}")


def walk(steps: list[str]) -> None:
    for step in steps:
        if act_here() == "left":
            halt("one exit off the route")
        room = latest_room(console())
        found = exits_of(room)
        here = plain(room).lower()
        exit_at = here.rfind("obvious exit")
        here = here[max(0, exit_at - 500):exit_at]
        if step == "northwest" and "northwestern extreme of upper broadway" in here:
            halt("priest holds the gate")
        if step not in found:
            halt(f"missing {step} exits={found}")
        chunk = send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
            halt(f"blocked {step}")
    act_here()


def backpack_items(text: str) -> list[str]:
    """Names from the backpack's one-line 'full with' list."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("full with:")
    if at < 0:
        at = low.rfind("contains:")
    if at < 0:
        return []
    blob = blob[at:]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    colon = blob.find(":")
    blob = blob[colon + 1:]
    blob = re.split(r"(?i)\bit is\b", blob, maxsplit=1)[0]
    blob = " ".join(blob.split())
    blob = blob.replace(" and ", ", ")
    names = []
    for part in blob.split(","):
        name = part.strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
            "",
            name,
            flags=re.I,
        )
        name = re.sub(r"^(?:pairs of|pair of)\s+", "", name, flags=re.I)
        if name and name.lower() not in [item.lower() for item in names]:
            names.append(name)
    return names


def sellable(name: str) -> bool:
    low = name.lower()
    if any(word in low for word in KEEP):
        return False
    return any(word in low for word in SELL_KIND)


def refused_names(text: str) -> list[str]:
    """Item names a general store refused in this reply."""
    found = []
    suffixes = (
        " is not worth enough to accept.",
        " are not worth enough to accept.",
        " has no value here.",
        " have no value here.",
        " can not be sold here.",
        " cannot be sold here.",
    )
    for line in plain(text).splitlines():
        low = " ".join(line.lower().split())
        name = ""
        for suffix in suffixes:
            if low.endswith(suffix):
                name = low[: -len(suffix)].strip()
                break
        if not name:
            continue
        for prefix in ("the ", "a ", "an "):
            if name.startswith(prefix):
                name = name[len(prefix) :]
                break
        for prefix in ("pair of ", "pairs of "):
            if name.startswith(prefix):
                name = name[len(prefix) :]
                break
        if name and name not in found:
            found.append(name)
    for line in plain(text).splitlines():
        low = " ".join(line.lower().split())
        if not low.startswith("you cannot sell "):
            continue
        name = low[len("you cannot sell ") :].strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|the|some|one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+",
            "",
            name,
        )
        name = re.sub(r"^(?:pairs? of)\s+", "", name)
        if name and name not in found:
            found.append(name)
    return found


def nickname_text(nick: str) -> str:
    """Live expansion of one nickname."""
    chunk = " ".join(plain(send(f"nickname {nick}", timeout=20)).split())
    marker = f"nickname {nick} expands to "
    at = chunk.lower().find(marker)
    if at < 0:
        return ""
    text = chunk[at + len(marker) :].strip()
    prompt = text.find(">")
    if prompt >= 0:
        text = text[:prompt].strip()
    if text.endswith("."):
        text = text[:-1].strip()
    return text


def trashloot_text() -> str:
    """Live trashloot expansion, including any except clause."""
    return nickname_text("trashloot")


# Discworld accepted trashloot nickname commands up to 1630 characters.
# A 2999-character nickname command stopped the client answering.
NICK_CMD_LIMIT = 1600


def nickname_command(nick: str, names: list[str]) -> str:
    """Full command that stores an &-joined nickname."""
    return f"nickname {'&'.join(names)} as {nick}"


def nickname_names(nick: str) -> list[str] | None:
    """Names on one nickname, or None when the nickname does not exist."""
    chunk = " ".join(plain(send(f"nickname {nick}", timeout=20)).split())
    if "does not exist" in chunk.lower():
        return None
    marker = f"nickname {nick} expands to "
    at = chunk.lower().find(marker)
    if at < 0:
        return []
    text = chunk[at + len(marker) :].strip()
    prompt = text.find(">")
    if prompt >= 0:
        text = text[:prompt].strip()
    if text.endswith("."):
        text = text[:-1].strip()
    names = []
    for part in text.split("&"):
        name = part.strip()
        if ">" in name:
            name = name.split(">", 1)[0].strip()
        if name:
            names.append(name)
    return names


def overflow_trash_nicks() -> list[tuple[str, list[str]]]:
    """trashloot2 and any later trashloot3, trashloot4, ... that already exist."""
    found: list[tuple[str, list[str]]] = []
    n = 2
    while n < 30:
        nick = "trashloot" if n == 1 else f"trashloot{n}"
        names = nickname_names(nick)
        if names is None:
            break
        if not names and n == 2:
            names = nickname_names(nick)
            if not names:
                break
        found.append((nick, names or []))
        n += 1
    return found


def _trash_keys(lists: list[tuple[str, list[str]]]) -> set[str]:
    keys: set[str] = set()
    for _nick, names in lists:
        for item in names:
            key = loot_key(item)
            if key:
                keys.add(key)
    return keys


def load_trash_lists(force: bool = False) -> list[tuple[str, list[str]]]:
    """Read trashloot and the overflow nicknames once, then reuse that list."""
    global _TRASH_LISTS, _TRASH_KEYS
    if _TRASH_LISTS is not None and not force:
        return _TRASH_LISTS
    lists = [("trashloot", nickname_names("trashloot") or [])]
    lists.extend(overflow_trash_nicks())
    _TRASH_LISTS = lists
    _TRASH_KEYS = _trash_keys(lists)
    return lists


def remember_trash_nick(nick: str, names: list[str]) -> None:
    """Keep the cached trash lists in step with the nickname just written."""
    global _TRASH_LISTS, _TRASH_KEYS
    lists = load_trash_lists()
    for index, (held, _names) in enumerate(lists):
        if held == nick:
            lists[index] = (nick, list(names))
            break
    else:
        lists.append((nick, list(names)))
    _TRASH_LISTS = lists
    _TRASH_KEYS = _trash_keys(lists)


def loot_alias_body() -> str:
    """Current loot alias expansion, without the trailing $*$."""
    chunk = " ".join(plain(send("alias loot", timeout=20)).split())
    at = chunk.lower().find("loot: ")
    if at < 0:
        return ""
    text = chunk[at + len("loot: ") :].strip()
    prompt = text.find(" >")
    if prompt >= 0:
        text = text[:prompt].strip()
    if text.endswith("$*$"):
        text = text[: -len("$*$")].strip()
    return text


def except_loot_nick(nick: str) -> None:
    """Add one trashloot nickname to the loot alias except list."""
    body = loot_alias_body()
    if not body or nick in body:
        if not body:
            status(f"loot alias unread for {nick}")
        return
    marker = "from every corpse"
    at = body.lower().find(marker)
    if at < 0:
        status(f"loot alias except missed {nick}")
        return
    head = body[:at].rstrip()
    tail = body[at:]
    if "&pennies" in head:
        head = head.replace("&pennies", f"&{nick}&pennies", 1)
    else:
        head = head + "&" + nick
    pib = "pib unkept all except "
    pib_at = tail.lower().find(pib)
    if pib_at >= 0:
        pib_end = tail.find(";", pib_at)
        clause = tail[pib_at:pib_end] if pib_end >= 0 else tail[pib_at:]
        if nick not in clause:
            grown = clause.rstrip() + "&" + nick
            tail = tail[:pib_at] + grown + (tail[pib_end:] if pib_end >= 0 else "")
    send("alias loot " + head + " " + tail, timeout=20)
    again = loot_alias_body()
    if nick not in again:
        status(f"loot alias missed {nick}")
        return
    status(f"loot alias excepts {nick}")


def write_trash_nick(nick: str, names: list[str], added: list[str]) -> bool:
    """Store names on one trashloot nickname and confirm the new names."""
    send(nickname_command(nick, names), timeout=20)
    checked = nickname_text(nick).lower()
    missing = [name for name in added if name not in checked]
    if missing:
        status(f"{nick} missed " + ", ".join(missing))
        return False
    status(f"{nick} added " + ", ".join(added))
    return True


def save_trash_open(nick: str, names: list[str]) -> None:
    """Record the trashloot number currently being filled."""
    global _TRASH_MAX
    _TRASH_MAX = {"nick": nick, "names": list(names)}
    try:
        TRASH_MAX_PATH.write_text(
            json.dumps({"nick": nick, "names": list(names)}),
            encoding="utf-8",
        )
    except OSError:
        pass


def trash_nick_number(nick: str) -> int:
    tail = nick.replace("trashloot", "")
    return int(tail) if tail.isdigit() else 2


def recorded_trash_current() -> tuple[str, list[str]]:
    """The recorded trashloot number and its names. Does not search aliases."""
    global _TRASH_MAX
    if _TRASH_MAX and _TRASH_MAX.get("nick"):
        return str(_TRASH_MAX["nick"]), list(_TRASH_MAX.get("names") or [])
    saved = {}
    try:
        saved = json.loads(TRASH_MAX_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        saved = {}
    nick = str(saved.get("nick") or "")
    names = [str(item) for item in (saved.get("names") or []) if str(item).strip()]
    if nick:
        save_trash_open(nick, names)
        return nick, names
    # Record the current number once from the loot alias, then keep it.
    body = loot_alias_body()
    found = [int(num) for num in re.findall(r"trashloot(\d+)", body)]
    number = max(found) if found else 2
    nick = f"trashloot{number}"
    names = nickname_names(nick) or []
    save_trash_open(nick, names)
    return nick, names


def add_trashloot(new_names: list[str]) -> None:
    """Add names to the recorded trashloot number until that nickname is full.

    Call this only after a general store refuses an item. Looting does not
    read or rewrite trashloot aliases. When the next name would pass
    NICK_CMD_LIMIT, the next number is started and saved as current.
    """
    wanted = []
    for name in new_names:
        key = loot_key(name)
        if key and key not in wanted and not is_coin(key):
            wanted.append(key)
    if not wanted:
        return
    nick, names = recorded_trash_current()
    for name in wanted:
        if name.lower() in {item.lower() for item in names}:
            continue
        created = False
        if names and len(nickname_command(nick, names + [name])) > NICK_CMD_LIMIT:
            number = trash_nick_number(nick) + 1
            nick = f"trashloot{number}"
            names = []
            created = True
        names = names + [name]
        send(nickname_command(nick, names), timeout=20)
        save_trash_open(nick, names)
        status(f"{nick} added {name}")
        if created:
            except_loot_nick(nick)


def note_unaccepted(name: str, reply: str = "") -> None:
    """Add a shop-unaccepted item to the first trashloot nickname that is not full."""
    remember_refuse(name, reply)
    add_trashloot([name] if name else refused_names(reply))


def remember_store_refuse(text: str) -> None:
    """If a store refused an item, add it to the first trashloot nickname that is not full."""
    refused = refused_names(text)
    if not refused:
        return
    sold = " ".join(plain(text).lower().split())
    keep = []
    for name in refused:
        # A mixed stack can refuse one pair and still buy the rest.
        if re.search(rf"you sell [^.]*\b{re.escape(name)}\b", sold):
            status(f"sold and refused {name}")
            continue
        keep.append(name)
    add_trashloot(keep)


SALE_COUNTS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12,
}
AM_SALE_UNITS = (
    (r"(\d+|one)\s+ankh-morpork\s+ten-dollars?", 1000),
    (r"(\d+|one)\s+ankh-morpork\s+half-dollars?", 50),
    (r"(\d+|one)\s+ankh-morpork\s+dollars?", 100),
    (r"(\d+|one)\s+ankh-morpork\s+ten-pence", 10),
    (r"(\d+|one)\s+ankh-morpork\s+pence", 1),
    (r"(\d+|one)\s+ankh-morpork\s+penn(?:y|ies)", 1),
)


def sale_total_pence(price: str) -> int | None:
    """Ankh-Morpork sale total in pence. Other coinage returns None."""
    low = price.lower()
    if "ankh-morpork" not in low:
        return None
    total = 0
    found = False
    for pattern, worth in AM_SALE_UNITS:
        for match in re.finditer(pattern, low):
            raw = match.group(1)
            total += (1 if raw == "one" else int(raw)) * worth
            found = True
    return total if found else None


def sale_piece(goods: str) -> tuple[int, str]:
    """Count and item name from one sold piece, such as 'two rapiers'."""
    count = 1
    first, _, rest = goods.partition(" ")
    if first.isdigit():
        count = int(first)
        goods = rest
    elif first in SALE_COUNTS:
        count = SALE_COUNTS[first]
        goods = rest
    return count, loot_key(goods)


def parse_sale_line(line: str) -> tuple[str, int, str, list[str]] | None:
    """Return item phrase, count, price text, and the sold item names."""
    match = re.match(r"you sell (.+) for (.+)\.$", " ".join(line.lower().split()))
    if not match:
        return None
    goods = match.group(1).strip()
    price = match.group(2).strip()
    mixed = bool(re.search(r", | and (?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|\d+) ", goods))
    if not mixed:
        count, name = sale_piece(goods)
        return name, count, price, [name]
    parts = re.split(r", | and ", goods)
    names = []
    count = 0
    for part in parts:
        piece_count, name = sale_piece(part.strip())
        if not name:
            continue
        count += piece_count
        if name not in names:
            names.append(name)
    return goods, count, price, names


def record_loot_sale(text: str) -> None:
    """Record each sold item price. Trashloot aliases change only when a store refuses an item."""
    remember_store_refuse(text)
    blob = " ".join(plain(text).split())
    for line in re.findall(r"You sell .+? for .+?\.", blob, flags=re.I):
        parsed = parse_sale_line(line)
        if not parsed:
            continue
        name, count, price, names = parsed
        total = sale_total_pence(price)
        try:
            import disc_db
            disc_db.save_sale_price(name, count if count else 1, total, price)
        except Exception as exc:
            status(f"sale price missed {name}: {exc}")
        shown = f"{total}p" if total is not None else price
        status(f"sale price {name} x{count if count else 1} {shown}")


SELL_KEEP = (
    "dictionary", "receipt", "rain cloak", "cloak", "oil", "gold ring",
    "waterskin", "pouch", "backpack", "scabbard", "sabre", "club",
    "collector", "torch", "lantern", "paper", "tea",
)
COIN_WORDS = (
    "dollar", "pence", "penny", "pennies", "coin", "money", "royal", "rhinu", "talent",
    "obol", "derech", "ducat", "forin", "livre", "guilder", "farthing",
    "sovereign", "shilling", "florin", "sixpence", "thruppence", "tuppence",
    "ha'penny", "halfpenny",
)
LANCRE_COIN = (
    "crown", "shilling", "sixpence", "thruppence", "tuppence", "penny",
    "pence", "penn", "farthing", "ha'penny", "half-penny", "halfpenny",
)


def is_coin(name: str) -> bool:
    """True for purse money. A sale must never offer coins."""
    low = name.lower().strip()
    if "lancre" in low and any(bit in low for bit in LANCRE_COIN):
        return True
    for word in COIN_WORDS:
        if word == "royal":
            # "Ankh-Morpork royal" is money. "royal blue" is a colour on loot.
            if re.search(r"(?<![a-z])royals?$", low) or re.search(r"(?<![a-z])royals?\s+coins?(?![a-z])", low):
                return True
            continue
        if re.search(rf"(?<![a-z]){re.escape(word)}s?(?![a-z])", low):
            return True
    return False


SHRAPNEL_WORDS = (
    "pence", "ten-pence", "half-dollar", "half-penny", "half-pennies",
    "obol", "toon", "saveloy", "rhinu",
)


def is_shrapnel(name: str) -> bool:
    """Small coins kept in the backpack for the guild trainer."""
    low = name.lower()
    return any(word in low for word in SHRAPNEL_WORDS)


def is_ocarina(name: str) -> bool:
    return "ocarina" in (name or "").lower()


def stow_ocarina() -> None:
    """Keep the cracked ocarina in the satchel, never the large backpack."""
    put = send("pis ocarina", timeout=20)
    if "you put" in plain(put).lower():
        return
    got = send("get ocarina from bp", timeout=20)
    if "you get" in plain(got).lower():
        send("pis ocarina", timeout=20)


def sell_keep(name: str) -> bool:
    """Coins, shrapnel, and the ocarina stay out of a general-store sale."""
    return is_coin(name) or is_shrapnel(name) or is_ocarina(name)


def is_sale_silver(name: str) -> bool:
    """Silver jewellery and pipes sold together for ten-dollar bills. Needles and coins stay."""
    low = name.lower()
    return "silver" in low and "needle" not in low and not is_coin(name)


def backpack_listing() -> str:
    """Look inside the backpack, opening it first when it is closed."""
    listing = send("look in bp", timeout=25)
    low = listing.lower()
    if "closed" in low or "cannot see inside" in low:
        send("open bp", timeout=20)
        listing = send("look in bp", timeout=25)
    return listing


def satchel_listing() -> str:
    """Look inside the satchel, opening it first when it is closed."""
    listing = send("look sa", timeout=25)
    low = listing.lower()
    if "closed" in low or "cannot see inside" in low:
        send("open sa", timeout=20)
        listing = send("look sa", timeout=25)
    return listing


_ITEM_START = re.compile(
    r"(?i)(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d+|some|pairs?)\b"
)


def split_listing_items(blob: str) -> str:
    """Split a container listing into items without breaking names like pink and blue."""
    blob = re.sub(r",\s+and\s+", ", ", blob, flags=re.I)
    while True:
        low = blob.lower()
        chosen = -1
        start = 0
        while True:
            at = low.find(" and ", start)
            if at < 0:
                break
            right = blob[at + 5 :].lstrip()
            # "pink and blue" stays one item. "skirt and a pair" is two items.
            if _ITEM_START.match(right):
                chosen = at
                break
            start = at + 1
        if chosen < 0:
            return blob
        blob = blob[:chosen] + ", " + blob[chosen + 5 :]


def backpack_stacks(text: str) -> list[tuple[int, bool, str]]:
    """Return (count, is_pair, name) from the latest backpack listing."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("full with:")
    if at < 0:
        at = low.rfind("contains:")
    if at < 0:
        return []
    blob = blob[at:]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    colon = blob.find(":")
    blob = blob[colon + 1 :] if colon >= 0 else blob
    blob = re.split(r"(?i)\bit is\b", blob, maxsplit=1)[0]
    blob = " ".join(blob.split())
    blob = split_listing_items(blob)
    counts = {
        "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
        "twelve": 12,
    }
    stacks = []
    for part in blob.split(","):
        raw = part.strip().rstrip(".")
        if not raw:
            continue
        count = 1
        first, _, rest = raw.partition(" ")
        if first.isdigit():
            count = int(first)
            raw = rest
        elif first.lower() in counts:
            count = counts[first.lower()]
            raw = rest
        pairs = bool(re.match(r"(?i)pairs? of\s+", raw))
        name = re.sub(r"(?i)^pairs? of\s+", "", raw).strip()
        name = re.sub(r"(?i)^worn\s+", "", name)
        name = name.replace('"', "")
        if name:
            stacks.append((count, pairs, name))
    return stacks


def stack_words(count: int, pairs: bool, name: str) -> str:
    if pairs and count > 1:
        return f"{count} pairs of {name}"
    if count > 1:
        return f"{count} {name}"
    if pairs:
        return f"pair of {name}"
    return name


def sale_label(count: int, pairs: bool, name: str) -> str:
    """Sell by the item word. Extra adjectives make the shop miss the stack.

    'black suede boots' sells as 'boots'.
    'red and blue flannel shirts' sells as 'shirts'.
    'pink and blue argyle knee socks' sells as 'socks'.
    """
    words = [word for word in name.replace('"', "").split() if word]
    label = words[-1] if words else name
    if count > 1:
        return f"{count} {label}"
    return label


def sale_plural(name: str) -> str:
    """Plural item word only. Adjectives split the stack, and counts are not used."""
    text = item_cmd_name(name or "")
    text = re.sub(r"(?i)^(sets?|pairs?) of\s+", "", text).strip()
    words = [word for word in text.replace('"', "").split() if word]
    last = words[-1] if words else text
    low = last.lower()
    if not last:
        return text
    if low.endswith("s") or low in ("underwear", "clothing", "equipment"):
        return last
    if low.endswith("y") and len(last) > 1 and last[-2].lower() not in "aeiou":
        return last[:-1] + "ies"
    return last + "s"


def sale_word(name: str, count: int) -> str:
    """Item word only. One item stays singular. A stack uses the plural."""
    plural = sale_plural(name)
    if count > 1:
        return plural
    text = item_cmd_name(name or "")
    text = re.sub(r"(?i)^(sets?|pairs?) of\s+", "", text).strip()
    words = [word for word in text.replace('"', "").split() if word]
    return words[-1] if words else plural


def get_all_from_bp(name: str, count: int = 2) -> str:
    """Get every matching backpack item by its item word, with no adjectives."""
    # Discworld rejects "get all boots". "get every boots" takes the stack.
    word = sale_word(name, count)
    tried = []
    for candidate in (word, sale_word(name, 1)):
        if candidate and candidate not in tried:
            tried.append(candidate)
        tail = candidate.split("-")[-1] if candidate else ""
        if tail and tail not in tried:
            tried.append(tail)
        if tail.endswith("s") and tail[:-1] not in tried:
            tried.append(tail[:-1])
    got = ""
    for candidate in tried:
        got = send(f"get every {candidate} from bp", timeout=20)
        if "you get" in got.lower():
            return got
    return got


def shop_full(text: str) -> bool:
    low = text.lower()
    return any(phrase in low for phrase in FULL) or "isn't buying" in low or "is not buying" in low


def sell_one_stack(count: int, pairs: bool, name: str) -> str:
    """Sell the gotten stack by its plural name. A full shop waits 10 seconds and retries."""
    if is_coin(name):
        status(f"not selling coins {name}")
        return ""
    label = sale_word(name, count)
    waits = 0
    while True:
        sold = send(f"sell every {label}", timeout=30)
        low = sold.lower()
        if shop_full(low):
            send(f"put every {label} in bp", timeout=20)
            waits += 1
            status(f"shop full, wait 10 {label}")
            if waits > 8:
                return sold
            time.sleep(10)
            got = get_all_from_bp(name, count)
            if "cannot find" in got.lower() or "no match" in got.lower():
                return got
            continue
        if "can't cope" in low or "cannot cope" in low:
            # The shop bought only part of the stack. Sell the plural again.
            replies = [sold]
            for _ in range(max(count, 1)):
                one = send(f"sell every {label}", timeout=30)
                if shop_full(one.lower()):
                    send(f"put every {label} in bp", timeout=20)
                    time.sleep(10)
                    get_all_from_bp(name, count)
                    one = send(f"sell every {label}", timeout=30)
                replies.append(one)
                if "you sell" not in one.lower():
                    return "\n".join(replies)
            return "\n".join(replies)
        return sold


def sell_carried_loot() -> bool:
    """Sell unkept carried loot one item at a time. True if a refusal was dropped."""
    dropped = False
    skipped = set()
    for _ in range(30):
        listing = send("inv", timeout=25)
        names = [
            name
            for name in carried_items(listing)
            if not sell_keep(name) and name.lower() not in skipped
        ]
        if not names:
            break
        name = names[0]
        label = sale_word(name, 1)
        if is_coin(name) or is_coin(label):
            skipped.add(name.lower())
            status(f"not selling coins {label}")
            continue
        if is_ocarina(name) or is_ocarina(label):
            stow_ocarina()
            skipped.add(name.lower())
            status("ocarina stays in sa")
            continue
        if is_sale_silver(name) or is_sale_silver(label):
            skipped.add(name.lower())
            status(f"hold silver {label}")
            continue
        waits = 0
        sold = ""
        while True:
            sold = send(f"sell every {label}", timeout=30)
            low = sold.lower()
            if shop_full(low):
                waits += 1
                status(f"shop full, wait 10 {label}")
                if waits > 8:
                    break
                time.sleep(10)
                continue
            break
        record_loot_sale(sold)
        low = sold.lower()
        if "you sell" in low:
            status(f"sold carried {label}")
            continue
        if shop_full(low):
            skipped.add(name.lower())
            status(f"still full {label}")
            continue
        if "previously decided to keep" in low:
            skipped.add(name.lower())
            status(f"kept {label}")
            continue
        if any(phrase in low for phrase in REFUSAL) or "you cannot sell" in low:
            if is_coin(name) or is_coin(label) or is_shrapnel(name):
                send(f"put {label} in bp", timeout=20)
                skipped.add(name.lower())
                status(f"kept coins {label}")
                continue
            note_unaccepted(name, sold)
            send(f"drop {label}", timeout=20)
            dropped = True
            skipped.add(name.lower())
            status(f"refused {name}")
            continue
        skipped.add(name.lower())
        status(f"unsold carried {label}")
    return dropped


def purse_listing(text: str) -> str:
    """Join the wrapped purse sentence from an inventory listing."""
    lines = plain(text).splitlines()
    for index, line in enumerate(lines):
        if not line.lower().startswith("your purse contains"):
            continue
        blob = line
        follow = index + 1
        while follow < len(lines) and not blob.rstrip().endswith("."):
            nxt = lines[follow].strip()
            if not nxt or nxt.startswith(">"):
                break
            blob += " " + nxt
            follow += 1
        return blob
    return ""


def stow_shrapnel() -> None:
    """Drop pennies, then put the remaining shrapnel in the backpack."""
    send("drop pennies", timeout=20)
    send("pib shrapnel", timeout=20)
    purse = purse_listing(send("inv", timeout=25))
    for count, name in re.findall(
        r"(\d+|one|some)\s+("
        r"Ankh-Morpork (?:ten-pence|half-dollars?)|"
        r"Agatean Empire (?:fifty-rhinus?|ten-rhinus?|half-rhinus?|"
        r"quarter-rhinus?|saveloy-rhinus?|rhinus?)"
        r")",
        purse,
        re.I,
    ):
        if count.lower() in ("one", "some"):
            send(f"put {name} in bp", timeout=20)
        else:
            send(f"put {count} {name} in bp", timeout=20)


def buy_gold_things() -> None:
    """At a general store, spend purse coins on gold and put that gold in the satchel."""
    send("get money from bp", timeout=20)
    bought_any = False
    for _ in range(40):
        bought = send("buy gold things", timeout=25)
        low = bought.lower()
        if "you buy" in low or "you pay" in low:
            bought_any = True
            status("bought gold things")
            continue
        if not bought_any and ("cannot find" in low or "no match" in low):
            offers = shop_metal_offers(send("list", timeout=25))
            for stock, label in offers:
                price = browse_price_pence(send(f"browse {label}", timeout=20))
                if price <= 0 and label.endswith("s"):
                    label = label[:-1]
                    price = browse_price_pence(send(f"browse {label}", timeout=20))
                if price <= 0:
                    status(f"gold price unknown {label}")
                    continue
                have = purse_pence(send("inv", timeout=25))
                want = min(stock, have // price) if stock > 0 else have // price
                if want <= 0:
                    status(f"cannot afford {label}")
                    continue
                named = send(buy_label(want, label), timeout=25)
                named_low = named.lower()
                if "you buy" not in named_low and "you pay" not in named_low:
                    named = send(f"buy {label}", timeout=25)
                    named_low = named.lower()
                if "you buy" in named_low or "you pay" in named_low:
                    bought_any = True
                    status(f"bought {label}")
                else:
                    status(f"gold buy failed {label}")
        break
    if not bought_any:
        status("no shop gold")
    put = send("put gold things in sa", timeout=20)
    low = put.lower()
    if "closed" in low:
        send("open sa", timeout=20)
        put = send("put gold things in sa", timeout=20)
        low = put.lower()
    if "you put" in low or "cannot find" in low or "no match" in low:
        return
    status("gold things not stashed in satchel")


def empty_sale_load() -> None:
    """Stash every coin on the horse. Shop gold is not bought."""
    if loot_mount_wanted():
        wait_for_gp(101)
        send("sta coins", timeout=20)
    else:
        status("skip coin stash, mount not ticked")
    packed = backpack_listing()
    carried = carried_items(send("inv", timeout=25))
    left = [
        stack
        for stack in backpack_stacks(packed)
        if not is_coin(stack[2]) and not is_shrapnel(stack[2]) and not is_sale_silver(stack[2])
    ]
    carried = [name for name in carried if not is_coin(name) and not is_sale_silver(name)]
    if left or carried:
        status(
            "sale load left bp="
            + ",".join(stack_words(*stack) for stack in left)
            + " carried="
            + ",".join(carried)
        )
        return
    status("coins left in bp")


def container_has_sale_silver(listing: str) -> bool:
    return any(is_sale_silver(name) for _count, _pairs, name in backpack_stacks(listing))


def put_stg_away() -> str:
    """Put unsold silver back so a failed sale does not leave the stack carried."""
    put = send("put stg in sa", timeout=20)
    low = put.lower()
    if "you put" in low or "cannot find" in low or "no match" in low:
        return put
    put = send("put stg in sa", timeout=20)
    if "you put" in put.lower() or "cannot find" in put.lower() or "no match" in put.lower():
        return put
    return put + "\n" + send("put stg in bp", timeout=20)


def sell_stg_stack(source: str) -> str:
    """Get the whole stg stack, sell it, and put any unsold silver back in the satchel."""
    got = send(f"get stg from {source}", timeout=20)
    low = got.lower()
    if "cannot find" in low or "no match" in low:
        got = send(f"get silver things except needles from {source}", timeout=20)
        low = got.lower()
    if "you get" not in low:
        return got
    sold = send("sell stg", timeout=30)
    if "cannot find" in sold.lower() or "no match" in sold.lower():
        sold = send("sell silver things except needles", timeout=30)
    put = put_stg_away()
    return got + "\n" + sold + "\n" + put


def sell_satchel_silver() -> bool:
    """Sell the whole silver stack, then put any unsold silver back in the satchel."""
    waits = 0
    for _ in range(20):
        carried = [
            name
            for name in carried_items(send("inv", timeout=25))
            if is_sale_silver(name)
        ]
        if carried:
            sold = send("sell stg", timeout=30)
            if "cannot find" in sold.lower() or "no match" in sold.lower():
                sold = send("sell silver things except needles", timeout=30)
            reply = sold + "\n" + put_stg_away()
        elif container_has_sale_silver(satchel_listing()):
            reply = sell_stg_stack("sa")
        elif container_has_sale_silver(backpack_listing()):
            reply = sell_stg_stack("bp")
        else:
            return False
        record_loot_sale(reply)
        low = reply.lower()
        if shop_full(low):
            waits += 1
            status("shop full, wait 10 stg")
            if waits > 8:
                return False
            time.sleep(10)
            continue
        waits = 0
        if "you sell" in low:
            status("sold stg")
            continue
        if "cannot find" in low or "no match" in low:
            return False
        status("unsold stg")
        return False
    return False


def shop_metal_item(name: str) -> bool:
    """Portable gold bought after a sale. Silver things are not bought."""
    low = name.lower()
    if any(word in low for word in ("needle", "coin", "chest", "gold-bound", "gold bound", "silver")):
        return False
    return "gold" in low


def shop_metal_offers(text: str) -> list[tuple[int, str]]:
    """Gold and silver stock from a shop list, as (count, buy name)."""
    found = []
    blob = plain(text)
    low = blob.lower()
    at = low.find("you find on offer")
    if at < 0:
        return found
    counts = {
        "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    }
    for raw in blob[at:].splitlines()[1:]:
        line = " ".join(raw.split()).rstrip(".")
        folded = line.lower()
        if not line or folded.startswith(("list from", ">>", ">")):
            continue
        stock = 1
        label = folded
        if folded.startswith("a large selection of "):
            stock = 20
            label = folded[len("a large selection of "):]
        elif folded.startswith("our very last "):
            label = folded[len("our very last "):]
        else:
            match = re.match(r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(.+)", folded)
            if match:
                raw_n = match.group(1)
                stock = int(raw_n) if raw_n.isdigit() else counts.get(raw_n, 1)
                label = match.group(2)
        label = re.sub(r"^(?:a|an|pair of|pairs of)\s+", "", label).strip()
        label = re.sub(r"\s+for\s+a\$\d+(?:\.\d+)?$", "", label).strip()
        if shop_metal_item(label) and label not in [item[1] for item in found]:
            found.append((stock, label))
    return found


def browse_price_pence(text: str) -> int:
    """One item price from a browse reply, in pence."""
    low = plain(text).lower()
    match = re.search(r"costs a\$(\d+)(?:\.(\d+))?", low)
    if match:
        dollars = int(match.group(1))
        frac = (match.group(2) or "0").ljust(2, "0")[:2]
        return dollars * 100 + int(frac)
    match = re.search(r"costs (\d+)p\b", low)
    if match:
        return int(match.group(1))
    return 0


def purse_pence(text: str) -> int:
    """Ankh-Morpork purse total in pence."""
    low = plain(text).lower()
    at = low.find("your purse contains")
    if at < 0:
        return 0
    purse = low[at:].splitlines()[0]
    total = 0
    for count, unit in re.findall(
        r"(\d+|one|some)\s+ankh-morpork (ten-dollars?|dollars?|half-dollars?|ten-pence|pence)",
        purse,
    ):
        n = 1 if count in ("one", "some") else int(count)
        if unit.startswith("ten-dollar"):
            total += n * 1000
        elif unit.startswith("dollar"):
            total += n * 100
        elif unit.startswith("half-dollar"):
            total += n * 50
        elif unit.startswith("ten-pence"):
            total += n * 10
        else:
            total += n
    return total


def buy_label(count: int, label: str) -> str:
    if count <= 1:
        return f"buy {label}"
    if label.endswith("s"):
        return f"buy {count} {label}"
    return f"buy {count} {label}s"


def stash_sale_silver() -> None:
    """Keep unsold silver except needles in the satchel, or the backpack if the satchel refuses it."""
    put = send("put stg in sa", timeout=20)
    low = put.lower()
    if "cannot find" in low or "no match" in low:
        put = send("put silver things except needles in sa", timeout=20)
        low = put.lower()
    if "you put" in low or "cannot find" in low or "no match" in low:
        return
    send("put stg in bp", timeout=20)


def buy_shop_metals() -> None:
    """Get backpack coins, buy shop gold, and stash it in the satchel."""
    send("get money from bp", timeout=20)
    offers = shop_metal_offers(send("list", timeout=25))
    if not offers:
        status("no shop gold")
    for stock, label in offers:
        price = browse_price_pence(send(f"browse {label}", timeout=20))
        if price <= 0 and label.endswith("s"):
            label = label[:-1]
            price = browse_price_pence(send(f"browse {label}", timeout=20))
        if price <= 0:
            status(f"metal price unknown {label}")
            continue
        have = purse_pence(send("inv", timeout=25))
        want = min(stock, have // price)
        if want <= 0:
            status(f"cannot afford {label}")
            continue
        bought = send(buy_label(want, label), timeout=25)
        low = bought.lower()
        if "you buy" not in low and "you pay" not in low:
            bought = send(f"buy {label}", timeout=25)
            low = bought.lower()
        if "you buy" in low or "you pay" in low:
            status(f"bought {label}")
        else:
            status(f"metal buy failed {label}")
    put = send("put trinkets in sa", timeout=20)
    if "you put" not in put.lower() and "cannot find" not in put.lower():
        send("put trinkets in bp", timeout=20)
        status("trinkets not stashed in satchel")


CLOTH_LOOK = (
    "cloth", "cotton", "silk", "wool", "linen", "velvet", "satin",
    "flannel", "tweed", "fabric", "worsted",
)
LEATHER_LOOK = (
    "leather", "hide", "suede", "dragonhide", "snakeskin", "patent leather",
)
CLOTH_NAMES = (
    "dress", "shirt", "trousers", "breeches", "robe", "skirt", "shorts",
    "blouse", "socks", "cloak", "coat", "tunic", "smock", "jacket",
    "underwear", "bodice", "stockings", "hat", "scarf", "gown", "kimono",
    "vest", "jumper", "sweater", "undershirt", "t-shirt", "corset",
    "boxers", "boxer",
)
LEATHER_NAMES = (
    "leather", "hide", "suede", "boot", "shoe", "sandal", "brigandine",
)


def _sale_skip_repair(name: str) -> bool:
    """Coins, silver, needles, and thread stay out of cloth loot repair."""
    low = name.lower()
    if is_coin(name) or is_shrapnel(name) or is_sale_silver(name):
        return True
    return any(word in low for word in ("needle", "spool", "thread", "sinew", "mistletoe"))


def _look_is_cloth(text: str, name: str) -> bool:
    """True when a looked-at loot item is cloth. Leather names and materials are excluded."""
    low = plain(text).lower()
    name_low = name.lower()
    if any(word in name_low for word in LEATHER_NAMES):
        return False
    if any(word in low for word in LEATHER_LOOK):
        return False
    if any(word in low for word in CLOTH_LOOK):
        return True
    return any(word in name_low for word in CLOTH_NAMES)


def _cloth_condition(name: str) -> str:
    return plain(send(f"cond {name}", timeout=20)).lower()


def _cloth_top(state: str) -> bool:
    """True when a cond reply shows top cloth condition."""
    low = state.lower()
    return "excellent condition" in low or "perfect condition" in low


def _mend_cloth_held(name: str) -> str:
    """Mend one carried cloth item until top condition. Leather is not passed here.

    Returns ok, tired, thread, or stuck.
    """
    state = _cloth_condition(name)
    if _cloth_top(state):
        status(f"cloth already excellent {name}")
        return "ok"
    unchanged = 0
    for _ in range(24):
        before = state
        threaded = send("thread small silver needle from thread spool", timeout=20)
        low = threaded.lower()
        if "cannot find" in low or "no match" in low or "empty" in low:
            send("drop empty spool", timeout=15)
            send("open pouch", timeout=15)
            restock = send("get thread spool from pouch", timeout=20)
            if "you get" not in restock.lower():
                status(f"cloth mend stopped, no thread {name}")
                return "thread"
            threaded = send("thread small silver needle from thread spool", timeout=20)
            low = threaded.lower()
            if "cannot find" in low or "no match" in low or "empty" in low:
                status(f"cloth mend stopped, no thread {name}")
                return "thread"
        mended = send(f"mend {name} with small silver needle", timeout=25)
        reply = " ".join(plain(mended).split())
        status(f"cloth mend {name}: {reply[-140:]}")
        low = mended.lower()
        if "too tired" in low:
            status(f"cloth mend stopped, too tired {name}")
            return "tired"
        state = _cloth_condition(name)
        if (
            _cloth_top(state)
            or "doesn't need to be mended" in low
            or "does not need to be mended" in low
            or "top condition" in low
            or "as good as new" in low
        ):
            status(f"cloth top {name}")
            return "ok"
        if state == before:
            unchanged += 1
        else:
            unchanged = 0
        if unchanged >= 8:
            status(f"cloth mend stuck {name}: {' '.join(state.split())[-80:]}")
            return "stuck"
    status(f"cloth mend unfinished {name}: {' '.join(state.split())[-80:]}")
    return "stuck"


def repair_cloth_loot() -> None:
    """Mend damaged cloth loot before sale. Leather loot is left for a later tannery visit."""
    stacks = [
        stack
        for stack in backpack_stacks(backpack_listing())
        if not _sale_skip_repair(stack[2])
    ]
    carried = [
        name
        for name in carried_items(send("inv", timeout=25))
        if not _sale_skip_repair(name)
    ]
    if not stacks and not carried:
        status("no loot to cloth-repair")
        return

    tools = False

    def ensure_tools() -> bool:
        nonlocal tools
        if tools:
            return True
        send("open pouch", timeout=15)
        got = send("get small silver needle&thread spool from pouch", timeout=20)
        if "you get" not in got.lower():
            got = send("get thread spool from pouch", timeout=20)
        if "you get" not in got.lower():
            status("cloth repair tools missing")
            return False
        if "small silver needle" not in got.lower():
            needle = send("get small silver needle from pouch", timeout=20)
            if "you get" not in needle.lower():
                status("cloth repair tools missing")
                return False
        held = send("hold small silver needle", timeout=15)
        held_low = held.lower()
        if "you hold" not in held_low and "already holding" not in held_low:
            status("cloth repair needle not held")
            return False
        tools = True
        return True

    stop = ""
    for name in carried:
        looked = send(f"look {item_cmd_name(name)}", timeout=20)
        if not _look_is_cloth(looked, name):
            continue
        if not ensure_tools():
            break
        stop = _mend_cloth_held(item_cmd_name(name))
        if stop in ("tired", "thread"):
            break

    if stop not in ("tired", "thread"):
        for count, pairs, name in stacks:
            label = sale_label(1, pairs, name)
            for _ in range(max(count, 1)):
                got = send(f"get {label} from bp", timeout=20)
                if "you get" not in got.lower() and label != name:
                    got = send(f"get {name} from bp", timeout=20)
                if "you get" not in got.lower():
                    status(f"cloth get missed {label}")
                    break
                looked = send(f"look {name}", timeout=20)
                if _look_is_cloth(looked, name) and ensure_tools():
                    stop = _mend_cloth_held(name)
                put = send(f"put {name} in bp", timeout=20)
                if "you put" not in put.lower() and label != name:
                    send(f"put {label} in bp", timeout=20)
                if stop in ("tired", "thread"):
                    break
            if stop in ("tired", "thread"):
                break

    if tools:
        put = send("put small silver needle&thread spool in pouch", timeout=20)
        if "you put" not in put.lower():
            send("put small silver needle in pouch", timeout=20)
            send("put thread spool in pouch", timeout=20)
        send("drop empty spool", timeout=15)


def sell_saddlebag_loot() -> bool:
    """Sell saddlebag loot when the horse tick is on. Leave sacks, kit, and towel."""
    if not loot_mount_wanted():
        return False
    listing = send("check dobin saddlebags", timeout=25)
    low = plain(listing).lower()
    if "cannot find" in low or "no match" in low or "saddlebags" not in low:
        status("no saddlebags to sell")
        return False
    dropped = False
    skipped = set()
    for _ in range(40):
        listing = send("check dobin saddlebags", timeout=25)
        stacks = [
            stack
            for stack in saddlebag_stacks(listing)
            if not horse_gear(stack[2])
            and not sell_keep(stack[2])
            and stack[2].lower() not in skipped
        ]
        if not stacks:
            break
        count, pairs, name = stacks[0]
        label = sale_word(name, count)
        got = send(f"retrieve every {label} from dobin", timeout=25)
        if "cannot find" in got.lower() or "no match" in got.lower():
            skipped.add(name.lower())
            status(f"saddlebag skip {label}")
            continue
        sold = send(f"sell every {label}", timeout=30)
        waits = 0
        while shop_full(sold.lower()) and waits < 8:
            waits += 1
            status(f"shop full, wait 10 {label}")
            time.sleep(10)
            sold = send(f"sell every {label}", timeout=30)
        record_loot_sale(sold)
        sale = sold.lower()
        if "you sell" in sale:
            status(f"sold saddlebag {label}")
            continue
        if shop_full(sale):
            send(f"stash {label} in dobin", timeout=25)
            skipped.add(name.lower())
            status(f"saddlebag full {label}")
            continue
        if any(phrase in sale for phrase in REFUSAL) or "you cannot sell" in sale:
            if horse_gear(name) or is_coin(name) or is_coin(label):
                send(f"stash {label} in dobin", timeout=25)
                skipped.add(name.lower())
                status(f"saddlebag kept {label}")
                continue
            note_unaccepted(name, sold)
            send(f"drop {label}", timeout=20)
            dropped = True
            skipped.add(name.lower())
            status(f"refused saddlebag {name}")
            continue
        send(f"stash {label} in dobin", timeout=25)
        skipped.add(name.lower())
        status(f"saddlebag unsold {label}")
    return dropped


def wake_if_bp_left() -> None:
    """Wake the agent when a sale leaves loot in the backpack."""
    listing = backpack_listing()
    left = [
        stack
        for stack in backpack_stacks(listing)
        if not is_coin(stack[2]) and not is_shrapnel(stack[2]) and not is_ocarina(stack[2])
    ]
    if not left:
        return
    names = ", ".join(stack_words(*stack) for stack in left)
    status("sale bp not empty " + names)
    import ritual_stall

    ritual_stall.wake("sell", "backpack not empty: " + names)


def sell_stacks() -> None:
    """Sell ordinary loot as-is, sell the whole silver stack, and stash coins on the horse."""
    if loot_blocked():
        return

    def work() -> None:
        skipped = set()
        # Sell as-is. Do not mend cloth loot during a sale.
        stow_ocarina()
        dropped = sell_carried_loot()
        for _ in range(80):
            listing = backpack_listing()
            stacks = [
                stack
                for stack in backpack_stacks(listing)
                if not sell_keep(stack[2]) and stack[2].lower() not in skipped
            ]
            if not stacks:
                break
            count, pairs, name = stacks[0]
            label = sale_word(name, count)
            if is_coin(name) or is_coin(label):
                skipped.add(name.lower())
                status(f"not selling coins {label}")
                continue
            if is_ocarina(name) or is_ocarina(label):
                got = send("get ocarina from bp", timeout=20)
                if "you get" in plain(got).lower():
                    stow_ocarina()
                skipped.add(name.lower())
                status("ocarina stays in sa")
                continue
            if is_sale_silver(name) or is_sale_silver(label):
                skipped.add(name.lower())
                status(f"hold silver {label}")
                continue
            got = get_all_from_bp(name, count)
            if "cannot find" in got.lower() or "no match" in got.lower():
                skipped.add(name.lower())
                status(f"sell skip {label}")
                continue
            sold = sell_one_stack(count, pairs, name)
            record_loot_sale(sold)
            low = sold.lower()
            if "you sell" in low:
                status(f"sold {label}")
                continue
            if shop_full(low):
                status(f"still full {label}")
                continue
            if "try something else" in low or "that doesn't work" in low:
                send(f"put {label} in bp", timeout=20)
                status(f"sale refused here {label}")
                break
            if any(phrase in low for phrase in REFUSAL) or "you cannot sell" in low:
                if is_coin(name) or is_coin(label) or is_shrapnel(name):
                    send(f"put {label} in bp", timeout=20)
                    skipped.add(name.lower())
                    status(f"kept coins {label}")
                    continue
                note_unaccepted(name, sold)
                send(f"drop {label}", timeout=20)
                dropped = True
                skipped.add(name.lower())
                status(f"refused {name}")
                continue
            send(f"put {label} in bp", timeout=20)
            status(f"unsold {label}")
        if sell_carried_loot():
            dropped = True
        if dropped:
            bury_dropped()
        packed = backpack_listing()
        left = [
            stack
            for stack in backpack_stacks(packed)
            if not is_shrapnel(stack[2]) and not is_coin(stack[2])
        ]
        if left:
            status("sale bp not empty, selling again")
            for _ in range(40):
                listing = backpack_listing()
                stacks = [
                    stack
                    for stack in backpack_stacks(listing)
                    if not sell_keep(stack[2]) and not is_sale_silver(stack[2])
                ]
                if not stacks:
                    break
                count, pairs, name = stacks[0]
                label = sale_word(name, count)
                got = get_all_from_bp(name, count)
                if "cannot find" in got.lower() or "no match" in got.lower():
                    break
                sold = sell_one_stack(count, pairs, name)
                record_loot_sale(sold)
                if "you sell" in sold.lower():
                    status(f"sold {label}")
                    continue
                if any(phrase in sold.lower() for phrase in REFUSAL) or "you cannot sell" in sold.lower():
                    if is_coin(name) or is_coin(label) or is_shrapnel(name):
                        send(f"put {label} in bp", timeout=20)
                        status(f"kept coins {label}")
                        break
                    note_unaccepted(name, sold)
                    send(f"drop {label}", timeout=20)
                    dropped = True
                    status(f"refused {name}")
                    continue
                send(f"put {label} in bp", timeout=20)
                status(f"unsold {label}")
                break
        if sell_saddlebag_loot():
            dropped = True
            bury_dropped()
        sell_satchel_silver()
        empty_sale_load()
        wake_if_bp_left()
        refresh_hover_panels()


    with_club_away(work)


def sell_pack() -> None:
    if loot_blocked():
        return

    def work() -> None:
        room = latest_room(console_tail())
        if in_shop(room):
            sell_stacks()
            return
        chunk = send("south")
        if "can't go" in chunk.lower():
            halt("no south shop")
        sell_stacks()
        send("north")

    with_club_away(work)


def refresh_hover_panels(drawer: bool = False) -> None:
    """Repopulate spectator hover buttons from one stats alias run."""
    send("stats", timeout=150)
    if drawer:
        send("look in drawer", timeout=25)
    status("hover panels refreshed")


def train() -> int:
    for skill in SKILLS:
        while True:
            chunk = send(f"advance {skill}", timeout=20)
            low = chunk.lower()
            if "you advance" in low or "advanced" in low:
                continue
            status(f"next {skill}")
            break
    scored = send("score", timeout=25)
    match = re.search(r"your current experience is\s+(\d+)", scored.lower())
    if not match:
        halt("no experience line")
    total = int(match.group(1))
    status(f"xp {total}")
    return total


def wait_room() -> None:
    deadline = time.time() + 90
    while time.time() < deadline:
        if "obvious exit" in console().lower():
            return
        time.sleep(1)
    halt("no room after login")


def at_drum(room: str) -> bool:
    """The Drum door is north, south, east, and west. God Street is a five-exit junction."""
    found = set(exits_of(room))
    low = plain(room).lower()
    return found == {"north", "south", "east", "west"} and ("drum" in low or "filigree" in low)


def leave_short_street() -> None:
    """North along Short Street to the Drum, then east to Shelox. Do not turn onto God Street."""
    for _ in range(12):
        act_here()
        room = latest_room(console())
        if at_drum(room):
            break
        found = exits_of(room)
        if "north" not in found:
            halt(f"missing north exits={found}")
        send("north")
    if not at_drum(latest_room(console())):
        halt("not at the drum")
    walk(["east", "east", "east"])


def at_shop_street() -> bool:
    low = here_text()
    return "shelox" in low or "cured head" in low


def here_text() -> str:
    """Only the latest room, so an older Broadway line cannot pick the route."""
    text = plain(console_tail())
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return text[-800:].lower()
    return text[max(0, at - 1400):at + 160].lower()


def main() -> None:
    wait_room()
    if still_fighting(console()[-5000:]):
        act_here()
    room = here_text()
    if "vomit" in room and "short street" in room:
        # South of the Drum door. The pub is north of the next room; do not enter it.
        walk(["north", "east", "east", "east"])
    elif "assassins' guild" in room or "assassins guild" in room or "guilds carriage" in room:
        walk(["southwest", "west", "west"])
    elif "lower broadway enters peasant parade" in room:
        # Southwest is the northwest corner. Northwest is the Brass Bridge.
        walk(["southwest", "west", "southwest", "west", "west"])
    elif "northwest corner of peasant parade" in room:
        # West is Filigree. Do not take the trainer path; that ends at the priest's gate.
        walk(["west", "southwest", "west", "west"])
    elif "southeast part of widdershins broadway" in room:
        # Fled here on the way back. Next planned steps are east, then the gate.
        walk(TO_TRAINER[22:])
    elif "southeast end of widdershins broadway" in room:
        walk(TO_TRAINER[23:])
    elif "widdershins broadway bends" in room:
        walk(TO_SHOP[6:])
    elif "high wall blocks the view" in room and "northwest" not in room:
        walk(TO_SHOP[5:])
    elif "northwestern extreme of upper broadway" in room:
        # Northwest is the gate. The priest is there. Shop loop leaves by southwest.
        walk(TO_SHOP[2:])
    elif "big pillory" in room:
        # North from the pillory is the bodyguard. The shop route goes northeast.
        walk(TO_SHOP[13:])
    elif "joculators" in room:
        # Fools' Guild door is west. The shop route continues north.
        walk(TO_SHOP[10:])
    elif "long bench" in room and "filigree" in room:
        # One east of the Shelox corner. West returns to the shop street.
        walk(["west"])
    elif "hatchett" in room:
        walk(TO_SHOP)
    elif "god street and baker street" in room:
        # East of Short Street. West returns to the Drum road. Do not go south.
        walk(["west", "west"])
        leave_short_street()
    elif "god street" in room:
        # Short Street is west. This street has no north exit.
        walk(["west"])
        leave_short_street()
    elif "short street" in room:
        # Mid Short Street. The priestess is south. North returns to the Drum.
        leave_short_street()
    elif at_shop_street():
        pass
    elif "kicklebury" in room:
        walk(FROM_KICKLEBURY)
        return
    else:
        halt("off the planned route")
    while True:
        # Broadway first, and stop before the priest gate. Then the Drum
        # and Short Street, then sell. Refused goods are dropped.
        walk(TO_TRAINER[:24])
        walk(TO_SHOP[2:])
        walk(DRUM_LOOP)
        sell_pack()


if __name__ == "__main__":
    main()
