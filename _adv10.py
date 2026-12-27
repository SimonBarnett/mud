"""Raise smithing, then black, then weapons and armour, stopping at 10 or a refusal."""
import re
import hunt_loop as h

ORDER = [
    "crafts.smithing",
    "crafts.smithing.black",
    "crafts.smithing.black.weapons",
    "crafts.smithing.black.armour",
]


def level_of(text: str, skill: str) -> int | None:
    low = text.lower()
    # "Your crafts.smithing.black.weapons skill is now level 10."
    match = re.search(rf"{re.escape(skill)} skill is now level (\d+)", low)
    if match:
        return int(match.group(1))
    match = re.search(r"now level (\d+)", low)
    if match:
        return int(match.group(1))
    return None


def main() -> None:
    for skill in ORDER:
        level = None
        for _ in range(6):
            chunk = h.send(f"advance {skill}")
            low = h.plain(chunk).lower()
            print(skill, low[-240:].replace("\n", " "))
            got = level_of(low, skill)
            if got is not None:
                level = got
            if level is not None and level >= 10 and skill != "crafts.smithing" and skill != "crafts.smithing.black":
                break
            if level is not None and level >= 10 and skill in ("crafts.smithing", "crafts.smithing.black"):
                break
            if any(word in low for word in ("not enough", "you do not have enough", "cannot advance", "can't advance", "only advance", "too low", "need to advance", "parent")):
                print("STOP", skill)
                if skill in ("crafts.smithing", "crafts.smithing.black"):
                    print("PARENT BLOCKED")
                    return
                break
            if "what?" in low or "try something else" in low:
                print("BAD", skill)
                return
        print("AT", skill, level)
    h.send("skills crafts.smithing.black")


if __name__ == "__main__":
    main()
