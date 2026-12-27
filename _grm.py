"""Assess dobin and do the care he needs. Food and grooming tools stay in the saddlebags."""
import re
import time

import hunt_loop as h

NEED = re.compile(
    r"^\s*(Burden|Fibre|Calories|Cleanliness|Stamina)\s+[.\s]*([0-9]+%|Empty|Very low|Low|Moderate|High|Very high|Full)\s*$",
    re.I | re.M,
)
WORD_PCT = {
    "empty": 0,
    "very low": 10,
    "low": 25,
    "moderate": 50,
    "high": 75,
    "very high": 90,
    "full": 100,
}


def say(cmd: str, timeout: float = 25) -> str:
    text = h.plain(h.send(cmd, timeout=timeout))
    print(text)
    print("---", flush=True)
    return text


def kicked(text: str) -> bool:
    return "get kicked" in text.lower() or "promptly get kicked" in text.lower()


def retry(cmd: str, ok_bits: tuple[str, ...], tries: int = 8) -> str:
    last = ""
    for _ in range(tries):
        last = say(cmd)
        low = last.lower()
        if kicked(last):
            time.sleep(0.4)
            continue
        if any(bit in low for bit in ok_bits):
            return last
        return last
    return last


def parse_needs(text: str) -> dict[str, int]:
    found = {}
    for name, raw in NEED.findall(text):
        token = raw.strip().lower()
        if token.endswith("%"):
            found[name.lower()] = int(token[:-1])
        else:
            found[name.lower()] = WORD_PCT.get(token, -1)
    return found


def assess() -> dict[str, int]:
    text = say("assess dobin")
    needs = parse_needs(text)
    print("NEEDS", needs, flush=True)
    return needs


def wait_eating() -> None:
    deadline = time.time() + 20
    while time.time() < deadline:
        tail = h.plain(h.console_tail()).lower()
        if "finishes eating" in tail[-800:]:
            return
        time.sleep(0.4)


def feed_until(food: str, key: str, needs: dict[str, int]) -> dict[str, int]:
    if needs.get(key, 100) >= 100:
        return needs
    got = retry(
        "retrieve sacks from dobin",
        ("you retrieve", "already", "cannot find"),
    )
    if "you retrieve" not in got.lower() and "sacks" not in h.plain(h.console_tail()).lower():
        # Sacks may already be held.
        inv = say("i")
        if "burlap sack" not in inv.lower():
            print("HALT no sacks", flush=True)
            return needs
    say("look in sacks")
    for _ in range(12):
        if needs.get(key, 0) >= 100:
            break
        taken = say("get handful of " + food + " from sacks")
        low = taken.lower()
        if "cannot find" in low or "no match" in low or "there is no" in low:
            print("NO", food, flush=True)
            break
        fed = say("feed " + food + " to dobin")
        if "too much" in fed.lower() or "not hungry" in fed.lower():
            break
        if "you feed" not in fed.lower():
            break
        wait_eating()
        needs = assess()
    stash = retry("stash sacks in dobin", ("you stash", "cannot find"))
    if kicked(stash) or "you stash" not in stash.lower():
        print("STASH SACKS", stash, flush=True)
    return assess()


def wait_groom() -> bool:
    deadline = time.time() + 150
    while time.time() < deadline:
        tail = h.plain(h.console_tail()).lower()
        if "looks nice and clean" in tail[-1500:]:
            return True
        if "can't groom" in tail[-800:] or "cannot groom" in tail[-800:]:
            return False
        time.sleep(0.5)
    return False


def groom(needs: dict[str, int]) -> dict[str, int]:
    if needs.get("cleanliness", 100) >= 100:
        return needs
    retry("retrieve grooming kit from dobin", ("you retrieve", "cannot find"))
    retry("retrieve towel from dobin", ("you retrieve", "cannot find"))
    bags = say("get pair of brown leather saddlebags from dobin")
    if "you remove" not in bags.lower() and "cannot find" not in bags.lower():
        print("HALT saddlebags", flush=True)
        return needs
    saddle = say("get pack saddle from dobin")
    if "you remove" not in saddle.lower() and "cannot find" not in saddle.lower():
        print("HALT pack saddle", flush=True)
        return needs
    start = say("groom dobin", timeout=20)
    if "can't groom" in start.lower() or "preparing to groom" not in start.lower():
        print("HALT groom", flush=True)
    elif not wait_groom():
        print("HALT groom unfinished", flush=True)
    say("dress dobin with pack saddle")
    say("dress dobin with saddlebags")
    retry("stash grooming kit in dobin", ("you stash", "cannot find"))
    retry("stash towel in dobin", ("you stash", "cannot find"))
    return assess()


def main() -> None:
    needs = assess()
    if not needs:
        print("HALT no assess", flush=True)
        return
    needs = feed_until("hay", "fibre", needs)
    needs = feed_until("oats", "calories", needs)
    needs = groom(needs)
    print("DONE", needs, flush=True)
    say("check dobin saddlebags")
    say("i")


if __name__ == "__main__":
    main()
