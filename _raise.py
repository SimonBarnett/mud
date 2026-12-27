"""At Hatchett, raise whichever of parrying, sword, and mace has the lowest bonus."""
import re
import time

import hunt_loop as h

ORDER = [
    "fighting.defence.parrying",
    "fighting.melee.sword",
    "fighting.melee.mace",
]
BONUS = {name: 9999 for name in ORDER}
BLOCKED = set()
STOP = (
    "lack of experience",
    "not enough",
    "don't have enough",
    "do not have enough",
    "cannot afford",
    "can't afford",
    "insufficient funds",
    "lack of money",
)


def fresh() -> str:
    h.send("look")
    text = h.console()
    return text[text.rfind(">> 'look'"):]


def room_here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


def to_hatchett() -> None:
    low = room_here()
    if "entrance to the headquarters" in low or "robert hatchett" in low:
        return
    raw = fresh()
    low = " ".join(h.plain(raw).lower().split())
    if "entrance to the headquarters" in low or "robert hatchett" in low:
        return
    if "training area" in low:
        h.send("southeast")
    h.send("northeast")
    room = " ".join(h.plain(fresh()).lower().split())
    h.status(room[:110])
    if "hatchett" not in room:
        h.halt("not with hatchett")


def read_bonuses() -> None:
    chunk = h.plain(h.send("skills fighting", timeout=25))
    time.sleep(0.8)
    if "return to continue" in h.plain(h.console()[-1500:]).lower():
        with h.CMDS.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("[[BLANK]]\n")
        time.sleep(2.0)
    chunk = h.plain(h.console()[-8000:])
    pats = {
        "fighting.defence.parrying": r"parrying\.+\s+\d+\s+(\d+)",
        "fighting.melee.sword": r"(?<![\w-])sword\.+\s+\d+\s+(\d+)",
        "fighting.melee.mace": r"mace\.+\s+\d+\s+(\d+)",
    }
    for name, pat in pats.items():
        found = re.findall(pat, chunk, re.I)
        if found:
            BONUS[name] = int(found[-1])
    h.status("BONUS " + " ".join(f"{n.split('.')[-1]}={BONUS[n]}" for n in ORDER))
    if any(BONUS[n] == 9999 for n in ORDER):
        h.halt("missing skill bonuses")


def lowest() -> str:
    floor = min(BONUS[n] for n in ORDER if n not in BLOCKED)
    for name in ORDER:
        if name not in BLOCKED and BONUS[name] == floor:
            return name
    return ORDER[0]


def main() -> None:
    to_hatchett()
    read_bonuses()
    for _ in range(40):
        skill = lowest()
        chunk = h.plain(h.send(f"advance {skill}", timeout=20))
        low = chunk.lower()
        if "you advance" not in low and "any further" not in low and not any(p in low for p in STOP):
            time.sleep(1.0)
            chunk = h.plain(h.console()[-900:])
            low = chunk.lower()
        if "any further" in low or "not at a high enough" in low:
            BLOCKED.add(skill)
            h.status(f"skip {skill}")
            if len(BLOCKED) == len(ORDER):
                break
            continue
        if any(p in low for p in STOP):
            h.status("STOP " + " ".join(chunk.split())[-160:])
            break
        match = re.search(r"from (\d+) to (\d+)", low)
        if not match or "you advance" not in low:
            h.status("STOP " + " ".join(chunk.split())[-180:])
            break
        h.status(f"{skill} {match.group(1)}->{match.group(2)}")
        read_bonuses()
    h.status("DONE " + " ".join(f"{n.split('.')[-1]}={BONUS[n]}" for n in ORDER))


if __name__ == "__main__":
    main()
