"""Street hunt from here. Short sword only. Lamp stays held. Loot and bury."""
import re
import time
from pathlib import Path

OUT = Path(r"D:\mud\play-console.txt")
CMDS = Path(r"D:\mud\cmds.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
DIRS = [
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west",
]
OPPOSITE = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
PREFER = ["northwest", "north", "northeast", "west", "east", "southeast", "south", "southwest"]
SKIP = (
    "wizard", "witch", "watch", "guard", "priest", "troll", "mercenary",
    "master", "shopkeeper", "assassin", "brat", "child", "hatchett", "robert",
    "gnoll", "sailor", "paperboy", "boy", "girl",
)
# The dead sailor's id must not be re-targeted. Other sailors are fine,
# so SKIP sailor only until we leave this room.
FLOOR_SKIP = (
    "lamp", "lantern", "sign", "poster", "fixture", "notice", "board",
    "standing", "gibbet", "pole", "barrel", "fountain", "arch", "gate",
)
EASY = ("easier", "easy", "fair", "weaker")
HARD = ("deadly", "stronger", "tougher", "equal")
BAD_ROOM = (
    "the shades", "watch house", "assassins' guild", "mended drum",
    "fools' guild", "post office", "embassy", "blood alley", "all jolson's",
    "mrs cake", "smithy", "bel-shamharoth",
)
POSTURE = re.compile(
    r"\bis (?:standing|sitting|lying|wandering|stumbling|walking|lurking|waiting|leaning|trudging|sneaking)\b",
    re.I,
)


def console() -> str:
    return ANSI.sub("", OUT.read_text(encoding="utf-8", errors="replace"))


def send(cmd: str, timeout: float = 25) -> str:
    before = console()
    print(">", cmd, flush=True)
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    token = f">> {cmd!r}"
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = console()
        fresh = text[len(before):] if text.startswith(before) else text[-3000:]
        if token not in fresh:
            time.sleep(0.25)
            continue
        after = fresh[fresh.rfind(token):]
        low = after.lower()
        queued = low.rfind("queued command")
        arrived = low.rfind("obvious exit")
        ready = after.rstrip().endswith(">")
        if cmd.split()[0] in DIRS:
            if arrived >= 0 and arrived > queued and ready:
                time.sleep(0.45)
                text = console()
                fresh = text[len(before):] if text.startswith(before) else text[-3000:]
                return fresh[fresh.rfind(token):]
        elif ready and "queued command" not in low:
            time.sleep(0.35)
            text = console()
            fresh = text[len(before):] if text.startswith(before) else text[-3000:]
            return fresh[fresh.rfind(token):]
        if any(bad in low for bad in ("what?", "try something else.", "you can't go")):
            return after
        time.sleep(0.25)
    print("HALT wait", cmd, flush=True)
    raise SystemExit(2)


def exits_of(blob: str) -> list[str]:
    low = blob.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return []
    window = " ".join(blob[at:].splitlines()[:4]).lower().split(">")[0]
    window = window.replace(" and ", ", ")
    return [d for d in DIRS if re.search(rf"\b{d}\b", window)]


def living(room: str) -> list[str]:
    found = []
    for line in room.splitlines():
        match = re.match(r"^(?:A|An)\s+(.+?)\s+is\b", line.strip(), re.I)
        if not match or not POSTURE.search(line):
            continue
        name = match.group(1)
        if " and " in name.lower() or "," in name:
            return []
        found.append(name)
    if len(found) != 1:
        return []
    name = found[0]
    if any(word in name.lower() for word in SKIP):
        return []
    return [name.split()[-1].lower().strip(".")]


def floor_items(room: str) -> list[str]:
    names = []
    for line in room.splitlines():
        match = re.match(r"There (?:is|are) (?:a |an |some )?(.+?) here\.?$", line.strip(), re.I)
        if not match:
            continue
        name = match.group(1).strip().rstrip(".")
        low = name.lower()
        if any(word in low for word in FLOOR_SKIP):
            continue
        names.append(name)
    return names


def loot_floor(room: str) -> None:
    for name in floor_items(room):
        send(f"get {name}")
        send(f"put {name} in backpack")


def loot_corpse() -> None:
    chunk = send("get all from corpse")
    low = chunk.lower()
    if "corpse" not in low:
        return
    got = ""
    for line in chunk.splitlines():
        if "you get" in line.lower() and "from" in line.lower():
            got = line
    if got:
        body = re.sub(r"(?i)^you get\s+", "", got)
        body = re.sub(r"(?i)\s+from the .*$", "", body)
        body = body.replace(" and ", ", ")
        for part in body.split(","):
            name = re.sub(r"^(?:a |an |some )", "", part.strip().rstrip("."), flags=re.I)
            if name:
                send(f"put {name} in backpack")
    send("bury corpse")
    print("BURIED", flush=True)


def fight(idword: str) -> None:
    chunk = send(f"kill {idword}", timeout=12)
    spec_at = -1
    started = console()
    mark = len(started) - len(chunk)
    if mark < 0:
        mark = 0
    deadline = time.time() + 90
    while time.time() < deadline:
        fresh = console()[mark:]
        low = fresh.lower()
        hp = list(re.finditer(r"hp:\s*(\d+)", low))
        if hp and int(hp[-1].group(1)) < 400:
            send("flee")
            print("FLEE low hp", flush=True)
            raise SystemExit(3)
        if "you kill" in low or ("cannot find any living" in low and "hp:" not in low[low.rfind("cannot find"):]):
            print("KILLED", idword, flush=True)
            return
        hits = list(re.finditer(r"gp:\s*(\d+)", low))
        if hits and hits[-1].start() > spec_at and int(hits[-1].group(1)) >= 64:
            spec_at = len(low) + 1
            if "can't muster" in low or "cannot muster" in low or "not fighting" in low:
                continue
            send(f"slash {idword} with short sword")
        time.sleep(0.4)
    print("HALT fight", idword, flush=True)
    raise SystemExit(2)


def pick(room: str, options: list[str], last: str | None) -> str | None:
    low = room.lower()
    if any(bad in low for bad in BAD_ROOM):
        print("HALT bad room", flush=True)
        raise SystemExit(4)
    back = OPPOSITE.get(last or "", "")
    ranked = [d for d in PREFER if d in options and d != back]
    if not ranked:
        ranked = [d for d in options if d != back] or options
    # Leave a gate into the gardens for a street exit.
    if "apothecary" in low or "gate to the west" in low:
        ranked = [d for d in ranked if d != "west"] or ranked
    if "open to the east" in low or "shop" in low and "east" in low:
        ranked = [d for d in ranked if d != "east"]
    return ranked[0] if ranked else None


def main() -> None:
    global SKIP
    room = send("look")
    if "corpse" in room.lower():
        loot_corpse()
    # Sailors further along the street are allowed.
    SKIP = tuple(word for word in SKIP if word != "sailor")
    last = "north"
    for _ in range(60):
        room = send("look")
        low = room.lower()
        if "you are dead" in low or "completely dead" in low:
            print("DEAD", flush=True)
            raise SystemExit(5)
        if len(exits_of(room)) == 1 and "corpse" not in low:
            step = exits_of(room)[0]
            print("LEAVE", step, flush=True)
            room = send(step)
            last = step
            continue
        loot_floor(room)
        if "corpse" in low:
            loot_corpse()
            room = send("look")
        ids = living(room)
        if ids:
            verdict = send(f"consider {ids[0]}").lower()
            if any(word in verdict for word in HARD) or not any(word in verdict for word in EASY):
                print("SKIP", ids[0], flush=True)
            else:
                fight(ids[0])
                loot_corpse()
                continue
        options = exits_of(console()[-2500:])
        step = pick(room, options, last)
        if not step:
            print("HALT no exit", options, flush=True)
            raise SystemExit(2)
        print("MOVE", step, flush=True)
        send(step)
        last = step
    print("DONE lap", flush=True)


if __name__ == "__main__":
    main()
