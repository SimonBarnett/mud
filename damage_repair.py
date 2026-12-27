"""Kept-item damage nicknames and field repair for cloth and leather.

When kept-item condition is read, update:
  dmgcloth   damaged cloth repaired with the silver needle and thread spool
  dmgleather damaged leather repaired with the heavy-duty needle and sinew spool
  dmgsmith   damaged metal that needs a smithy

Cloth and leather are mended at the current location. Reset repairs only
damaged kept items, then reads condition again and refreshes the nicknames.
"""
from __future__ import annotations

import re

import hunt_loop as h

TOP = {"excellent", "perfect"}
EMPTY = "no damaged item"
NICKS = ("dmgcloth", "dmgleather", "dmgsmith")

# command name, class, phrases that identify the kept item
KEPT = (
    ("durable loose-fitting brown linen cloak", "cloth", ("linen cloak",)),
    ("durable brown linen medium satchel", "cloth", ("linen medium satchel",)),
    ("large backpack", "cloth", ("large backpack",)),
    ("leggings", "leather", ("leggings",)),
    ("shirt", "leather", ("grflx leather shirt", "leather shirt")),
    ("grflx hide boots", "leather", ("grflx hide boots", "hide boots")),
    ("grflx leather gloves", "leather", ("grflx leather gloves",)),
    ("leather greaves", "leather", ("leather greaves",)),
    ("jagged grflx leather bevor", "leather", ("leather bevor", "bevor")),
    ("leather shoulder pouch", "leather", ("shoulder pouch", "leather shoulder pouch")),
    ("light brown waterskin", "leather", ("waterskin",)),
    ("sabre scabbard", "leather", ("sabre scabbard",)),
    ("belt loop", "leather", ("belt loop",)),
    ("sabre", "smith", ("cavalry sabre", "sabre")),
    ("club", "smith", ("klatchian steel club", "steel club")),
    ("crested steel helm", "smith", ("steel helm", "crested steel helm")),
    ("steel breastplate", "smith", ("steel breastplate", "breastplate")),
    ("mail hauberk", "smith", ("mail hauberk", "hauberk")),
)

COND_LINE = re.compile(
    r"^(?:The|A|An)\s+(.+?)\s+(?:\(\d+\)\s+)?is\s+(?:in\s+(.+?)\s+condition|a complete wreck)\.?$",
    re.I,
)


def reply_text(cmd: str, timeout: float = 40) -> str:
    return h.plain(h.send(cmd, timeout=timeout))


def _clean(name: str) -> str:
    return re.sub(r"\s+", " ", (name or "").strip().lower())


def kept_item(name: str) -> tuple[str, str] | None:
    """Return (command name, class) for a kept repair item."""
    low = _clean(name)
    low = re.sub(r"^(?:a|an|the|pair of|pairs of)\s+", "", low)
    # Sabre scabbard must win over sabre. Club is the steel club, not a loop.
    ordered = sorted(KEPT, key=lambda row: max(len(token) for token in row[2]), reverse=True)
    for command, kind, tokens in ordered:
        if any(token in low for token in tokens):
            if command == "sabre" and "scabbard" in low:
                continue
            return command, kind
    return None


def _plain_condition_text(text: str) -> str:
    cleaned = re.sub(r"\x1b\[[0-9;]*m", "", str(text or ""))
    cleaned = re.sub(r"\d+(?:;\d+)*m", "", cleaned)
    return cleaned.replace("\r", "")


def parse_conditions(text: str) -> list[dict]:
    """Condition rows from cond all, the condition alias, or a single cond."""
    found = []
    buf = ""
    for line in _plain_condition_text(text).splitlines():
        stripped = line.strip()
        if stripped.startswith(">"):
            stripped = stripped.lstrip("> ").strip()
        if not stripped:
            continue
        done = re.search(r"(?:condition|wreck)\.?", stripped, re.I)
        if buf:
            buf = buf + " " + stripped
            if re.search(r"(?:condition|wreck)\.?", buf, re.I):
                stripped = buf
                buf = ""
            else:
                continue
        elif re.match(r"^(?:The|A|An)\s+", stripped, re.I) and not done:
            buf = stripped
            continue
        match = COND_LINE.match(stripped)
        if not match:
            # A trailing colour remnant can sit after the condition sentence.
            match = COND_LINE.match(re.sub(r"\s+\S+$", "", stripped))
        if not match:
            continue
        name = match.group(1).strip()
        state = "complete wreck" if match.group(2) is None else match.group(2).strip().lower()
        found.append({"name": name, "condition": state})
    return found


def damaged_groups(rows: list[dict]) -> dict[str, list[str]]:
    """Damaged kept items grouped by repair class. Excellent items are omitted."""
    groups = {"cloth": [], "leather": [], "smith": []}
    seen = set()
    for row in rows:
        hit = kept_item(row.get("name") or "")
        if not hit:
            continue
        command, kind = hit
        if command in seen:
            continue
        seen.add(command)
        state = (row.get("condition") or "").strip().lower()
        if state in TOP:
            continue
        groups[kind].append(command)
    return groups


def nickname_command(nick: str, items: list[str]) -> str:
    pattern = "&".join(items) if items else EMPTY
    return f"nickname {pattern} as {nick}"


def nickname_commands(groups: dict[str, list[str]]) -> list[str]:
    return [
        nickname_command("dmgcloth", groups.get("cloth") or []),
        nickname_command("dmgleather", groups.get("leather") or []),
        nickname_command("dmgsmith", groups.get("smith") or []),
    ]


def update_nicknames(groups: dict[str, list[str]]) -> None:
    for cmd in nickname_commands(groups):
        reply = reply_text(cmd, timeout=20)
        low = reply.lower()
        print("NICK", " ".join(reply.split())[-180:])
        if "nickname" not in low and "added" not in low and "changed" not in low:
            print("FAULT", cmd)
            raise SystemExit(2)


def read_kept_condition() -> tuple[list[dict], dict[str, list[str]]]:
    """Read kept-item condition, including sheathed weapons, and classify damage."""
    chunks = [
        reply_text("cond all sorting down", timeout=25),
        reply_text("cond sabre in scabbard", timeout=20),
        reply_text("cond club in belt loop", timeout=20),
    ]
    rows = []
    for chunk in chunks:
        rows.extend(parse_conditions(chunk))
    groups = damaged_groups(rows)
    print(
        "DAMAGE",
        "cloth",
        groups["cloth"] or "-",
        "leather",
        groups["leather"] or "-",
        "smith",
        groups["smith"] or "-",
    )
    return rows, groups


def refresh_damage_nicknames() -> dict[str, list[str]]:
    """Condition kept items and create or update the three damage nicknames."""
    _rows, groups = read_kept_condition()
    update_nicknames(groups)
    return groups


def _need_mend(reply: str) -> bool:
    low = reply.lower()
    if "doesn't need to be mended" in low or "does not need to be mended" in low:
        return False
    if "looks as good as new" in low or "top condition" in low:
        return False
    return True


def _item_condition(command: str) -> str:
    if command == "sabre":
        text = reply_text("cond sabre in scabbard", timeout=20)
    elif command == "club":
        text = reply_text("cond club in belt loop", timeout=20)
    else:
        text = reply_text(f"cond {command}", timeout=20)
    rows = parse_conditions(text)
    if not rows:
        return ""
    return rows[-1]["condition"]


def _restore_worn(command: str) -> None:
    wear = reply_text(f"wear {command}", timeout=20)
    if "you wear" not in wear.lower() and "already wearing" not in wear.lower():
        print("FAULT wear", command, " ".join(wear.split())[-160:])
        raise SystemExit(2)


def mend_item(command: str, needle: str, spool: str) -> None:
    """Mend one worn kept item here, rethreading before each attempt."""
    for _ in range(6):
        threaded = reply_text(f"thread {needle} from {spool}", timeout=20)
        low = threaded.lower()
        if "thread" not in low and "already threaded" not in low:
            print("FAULT thread", needle, " ".join(threaded.split())[-160:])
            raise SystemExit(2)
        removed = reply_text(f"remove {command}", timeout=20)
        if "you remove" not in removed.lower() and "not wearing" not in removed.lower():
            print("FAULT remove", command, " ".join(removed.split())[-160:])
            raise SystemExit(2)
        mended = reply_text(f"mend {command} with {needle}", timeout=25)
        print("MEND", command, " ".join(mended.split())[-160:])
        _restore_worn(command)
        low = mended.lower()
        if "too tired" in low or "cannot find" in low or "can't find" in low:
            print("FAULT mend", command)
            raise SystemExit(2)
        state = _item_condition(command)
        if state in TOP:
            return
        if "doesn't need to be mended" in low or "does not need to be mended" in low:
            return
        if "looks as good as new" in low and state in TOP:
            return
    state = _item_condition(command)
    if state not in TOP:
        print("FAULT still damaged", command, state)
        raise SystemExit(2)


def _fetch_tools(needle: str, spool: str) -> None:
    opened = reply_text("open pouch", timeout=15)
    if "cannot find" in opened.lower():
        print("FAULT open pouch")
        raise SystemExit(2)
    got = reply_text(f"get {needle}&{spool} from pouch", timeout=20)
    if "you get" not in got.lower():
        print("FAULT get repair tools", " ".join(got.split())[-160:])
        raise SystemExit(2)
    held = reply_text(f"hold {needle}", timeout=15)
    if "you hold" not in held.lower() and "already holding" not in held.lower():
        print("FAULT hold", needle)
        raise SystemExit(2)


def _stow_tools(needle: str, spool: str) -> None:
    put = reply_text(f"put {needle}&{spool} in pouch", timeout=20)
    if "you put" not in put.lower():
        print("FAULT put repair tools in pouch", " ".join(put.split())[-160:])
        raise SystemExit(2)


def repair_here(groups: dict[str, list[str]]) -> None:
    """Mend damaged cloth and leather at the current location with pouch mats."""
    cloth = list(groups.get("cloth") or [])
    leather = list(groups.get("leather") or [])
    if cloth:
        _fetch_tools("small silver needle", "thread spool")
        for command in cloth:
            mend_item(command, "small silver needle", "thread spool")
        _stow_tools("small silver needle", "thread spool")
    if leather:
        _fetch_tools("heavy-duty needle", "sinew spool")
        for command in leather:
            mend_item(command, "heavy-duty needle", "sinew spool")
        _stow_tools("heavy-duty needle", "sinew spool")


def _fix_until_top(command: str, prepare: str, restore: str) -> None:
    if prepare:
        reply_text(prepare, timeout=20)
    for _ in range(4):
        fixed = reply_text(f"fix {command}", timeout=25)
        print("FIX", command, " ".join(fixed.split())[-160:])
        low = fixed.lower()
        if "too tired" in low:
            print("FAULT too tired to fix", command)
            raise SystemExit(2)
        if "already in top condition" in low or "top condition" in low:
            break
        state = _item_condition(command)
        if state in TOP:
            break
    else:
        state = _item_condition(command)
        if state not in TOP:
            print("FAULT still damaged", command, state)
            raise SystemExit(2)
    if restore:
        reply_text(restore, timeout=20)


def repair_smith(groups: dict[str, list[str]]) -> None:
    """Fix only damaged smithy items, restoring each before the next."""
    smith = list(groups.get("smith") or [])
    actions = {
        "sabre": ("draw sabre", "sheathe sabre"),
        "club": ("draw club", "sheathe club"),
        "crested steel helm": ("remove crested steel helm", "wear crested steel helm"),
        "steel breastplate": ("remove steel breastplate", "wear steel breastplate"),
        "mail hauberk": ("remove mail hauberk", "wear mail hauberk"),
    }
    for command in smith:
        prepare, restore = actions.get(command, ("", ""))
        _fix_until_top(command, prepare, restore)
