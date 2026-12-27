"""Train at the Trainer using the parrying, sword, specials, and tactics rules.

Mace is never advanced with experience. It is left to combat teaching moments.
Each choice is deterministic: the same bonuses always pick the same skill.
"""
import re
import sys

import hunt_loop as h

STOP = (
    "lack of experience",
    "lack of money",
    "not enough",
    "don't have enough",
    "do not have enough",
    "cannot afford",
    "can't afford",
    "insufficient funds",
    "any further",
    "not at a high enough",
)

# Bonus gaps are measured from the live skills listing.
PARRY_AHEAD_MIN = 5
PARRY_AHEAD_MAX = 10
SPECIAL_BEHIND_MIN = 15
SPECIAL_BEHIND_MAX = 20
TACTICS_BEHIND_MIN = 35
TACTICS_BEHIND_MAX = 45
TACTICS_LEVEL_MIN = 200
MAX_ADVANCES = 2000
TRAIN_SKILLS = (
    "fighting.defence.parrying",
    "fighting.melee.sword",
    "fighting.special.weapon",
    "fighting.special.tactics",
)
XP_STOP = ("lack of experience",)
MONEY_STOP = (
    "lack of money",
    "not enough",
    "don't have enough",
    "do not have enough",
    "cannot afford",
    "can't afford",
    "insufficient funds",
)
CAP_STOP = ("any further", "not at a high enough")


def room_here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


def at_hatchett() -> bool:
    text = h.plain(h.console()).lower()
    at = text.rfind("obvious exit")
    if at < 0:
        return False
    room = text[max(0, at - 1800) : at + 220]
    return "robert hatchett" in room or "entrance to the headquarters" in room


def latest_skills() -> str:
    text = h.plain(h.console())
    at = text.lower().rfind(">> 'skills fighting'")
    if at < 0:
        return ""
    return text[at:]


def read_skills() -> dict:
    h.send("skills fighting", timeout=25)
    chunk = latest_skills()
    if "return to continue" in chunk.lower():
        h.send("[[BLANK]]", timeout=15)
        chunk = latest_skills() + "\n" + h.plain(h.console()[-2000:])
    found = {}
    patterns = {
        "sword": r"(?<![\w-])sword\.+\s+(\d+)\s+(\d+)",
        "parrying": r"parrying\.+\s+(\d+)\s+(\d+)",
        "mace": r"(?<![\w-])mace\.+\s+(\d+)\s+(\d+)",
        "special": r"\|\s+\|\s+weapon\.+\s+(\d+)\s+(\d+)",
        "tactics": r"tactics\.+\s+(\d+)\s+(\d+)",
    }
    for name, pattern in patterns.items():
        hits = re.findall(pattern, chunk, re.I)
        if not hits:
            raise SystemExit(f"FAULT missing {name} in skills fighting")
        found[name] = hits[-1]
    sword_level, sword_bonus = (int(found["sword"][0]), int(found["sword"][1]))
    parry_level, parry_bonus = (int(found["parrying"][0]), int(found["parrying"][1]))
    mace_level, mace_bonus = (int(found["mace"][0]), int(found["mace"][1]))
    special_level, special_bonus = (int(found["special"][0]), int(found["special"][1]))
    tactics_level, tactics_bonus = (int(found["tactics"][0]), int(found["tactics"][1]))
    return {
        "sword": (sword_level, sword_bonus),
        "parrying": (parry_level, parry_bonus),
        "mace": (mace_level, mace_bonus),
        "special": (special_level, special_bonus),
        "tactics": (tactics_level, tactics_bonus),
    }


def choose(skills: dict) -> tuple[str, str]:
    """Return the skill to advance, or empty when the rules are already met."""
    sword = skills["sword"][1]
    parry = skills["parrying"][1]
    special = skills["special"][1]
    tactics_level, tactics = skills["tactics"]
    parry_gap = parry - sword
    special_gap = sword - special
    tactics_gap = parry - tactics

    # Survival first: parrying must stay 5 to 10 ahead of sword.
    if parry_gap < PARRY_AHEAD_MIN:
        return "fighting.defence.parrying", f"parrying is only {parry_gap} ahead of sword"
    # Specials before more sword, while special.weapon is more than 20 behind.
    if special_gap > SPECIAL_BEHIND_MAX:
        return "fighting.special.weapon", f"special.weapon is {special_gap} behind sword"
    # Tactics only while it is short of level 200 or more than 45 behind parrying.
    if tactics_level < TACTICS_LEVEL_MIN:
        return "fighting.special.tactics", f"tactics level {tactics_level} is below {TACTICS_LEVEL_MIN}"
    if tactics_gap > TACTICS_BEHIND_MAX:
        return "fighting.special.tactics", f"tactics is {tactics_gap} behind parrying"
    # Sword only while parrying can stay at least 5 ahead after one sword level.
    if parry_gap > PARRY_AHEAD_MIN:
        return "fighting.melee.sword", f"parrying is {parry_gap} ahead of sword"
    # Rules are met, but training continues until experience runs out.
    return "fighting.defence.parrying", "rules met, continuing until experience runs out"


def report(skills: dict) -> None:
    sword = skills["sword"][1]
    parry = skills["parrying"][1]
    special = skills["special"][1]
    tactics_level, tactics = skills["tactics"]
    mace = skills["mace"][1]
    print(
        "skills:"
        f" parrying {skills['parrying'][0]}/{parry}"
        f" sword {skills['sword'][0]}/{sword}"
        f" special.weapon {skills['special'][0]}/{special}"
        f" tactics {tactics_level}/{tactics}"
        f" mace {skills['mace'][0]}/{mace}"
    )
    print(
        "gaps:"
        f" parrying-sword {parry - sword}"
        f" sword-special {sword - special}"
        f" parrying-tactics {parry - tactics}"
        f" sword-mace {sword - mace}"
    )
    if not (sword - 20 <= mace <= sword - 10):
        print("mace: left for combat teaching moments, not advanced with experience")
    if SPECIAL_BEHIND_MIN <= sword - special <= SPECIAL_BEHIND_MAX:
        print("special.weapon: within 15 to 20 of sword")
    if tactics_level >= TACTICS_LEVEL_MIN and TACTICS_BEHIND_MIN <= parry - tactics <= TACTICS_BEHIND_MAX:
        print("tactics: level 200+ and within 35 to 45 of parrying")


def take_pennies() -> None:
    """Move backpack money into the purse before paying the Trainer."""
    reply = h.plain(h.send("get money from bp", timeout=25))
    print("MONEY", " ".join(reply.split())[-160:])


def advance(skill: str) -> str:
    take_pennies()
    reply = h.plain(h.send("advance " + skill, timeout=25))
    return reply


def main() -> None:
    if not at_hatchett():
        print("FAULT not at the Trainer")
        raise SystemExit(2)
    skills = read_skills()
    report(skills)
    trained = 0
    skipped = set()
    while trained < MAX_ADVANCES:
        skill, reason = choose(skills)
        if skill in skipped:
            skill = next((name for name in TRAIN_SKILLS if name not in skipped), "")
            reason = "chosen skill cannot advance, trying another"
        if not skill:
            print("DONE out of experience")
            return
        print(f"advance {skill}: {reason}")
        reply = advance(skill)
        low = reply.lower()
        line = " ".join(reply.split())
        if "you advance your skill" in low:
            trained += 1
            skills = read_skills()
            report(skills)
            continue
        if any(phrase in low for phrase in XP_STOP + MONEY_STOP + CAP_STOP):
            print("SKIP " + skill + " " + line[-200:])
            skipped.add(skill)
            if len(skipped) == len(TRAIN_SKILLS):
                skills = read_skills()
                report(skills)
                if any(phrase in low for phrase in XP_STOP):
                    print("DONE out of experience")
                elif any(phrase in low for phrase in MONEY_STOP):
                    print("DONE out of money")
                else:
                    print("DONE no further advances")
                return
            continue
        print("STOP " + line[-240:])
        skills = read_skills()
        report(skills)
        raise SystemExit(2)
    print("STOP advance cap")
    raise SystemExit(4)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--choose":
        # Offline check: print the next skill from the latest console listing.
        skills = read_skills()
        report(skills)
        skill, reason = choose(skills)
        print("NEXT", skill or "none", reason)
    else:
        main()
