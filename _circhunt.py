"""Walk a saved route. If a step is not an exit, replace the unused suffix and continue.

Do not retrace rooms already walked, and do not reverse the last step.
"""
import re
import sys
import time

import disc_db
import hunt_loop as h
import route_graph as g

START = "Palace Guard headquarters entrance"
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
BUILDING = (
    "shop", "store", "stall", "temple", "bank", "university", " hall",
    "pub", " bar", "house", "foyer", "emporium", "armoury", "smithy",
    "training", "practice", "message room", "courtyard", "vault",
    "cell", "watch house", "jolson", "potion", "blood alley",
    "mended drum", "drum pub", "tent", "grunt",
)
STREET = (
    "street", "broadway", "parade", "maul", "plaza", "road", "lane",
    "square", "gate", "soap", "cheapside", "filigree", "cham", "sator",
    "kicklebury", "turnwise", "widdershins", "alley", "corner", "junction",
)


def key_of(name: str) -> str:
    low = name.lower().replace("\n", " ")
    if "gate to the patrician" in low or "patrician's palace gate" in low:
        return "patrician's palace gate"
    if "entrance to the headquarters" in low or name == START:
        return "palace guard headquarters entrance"
    low = re.sub(r"[^a-z0-9 ]+", " ", low)
    return " ".join(low.split())[:180]


def street(name: str) -> bool:
    if key_of(name) == "palace guard headquarters entrance":
        return True
    low = name.lower()
    if any(b in low for b in BUILDING):
        return False
    return any(s in low for s in STREET)

ROUTE = "hq-street-circuit"


def load():
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [(row[0], row[1] or "") for row in cur.fetchall()]


def save(steps):
    disc_db.save_route(
        ROUTE,
        steps,
        "Two-way streets from the Palace Guard entrance. Repaired in place when a step was not an exit.",
        "headquarters street circuit",
        "Starts and ends at the Palace Guard headquarters entrance. No buildings.",
    )


def links():
    fwd = {}
    for src, outs in g.graph().items():
        if not street(src):
            continue
        a = key_of(src)
        for direction, dest in outs:
            if street(dest):
                b = key_of(dest)
                if a != b:
                    fwd.setdefault(a, {}).setdefault(b, direction)
    return fwd


def repair(here_key, goal_key, visited, last_step):
    """Shortest street path that does not re-enter a walked room or reverse last_step."""
    fwd = links()
    banned = set(visited)
    banned.discard(goal_key)
    back = BACK.get(last_step or "")
    queue = [(here_key, [])]
    seen = {here_key}
    while queue:
        node, path = queue.pop(0)
        for dest, direction in fwd.get(node, {}).items():
            if dest in seen or dest in banned:
                continue
            if not path and back and direction == back:
                continue
            rev = fwd.get(dest, {}).get(node)
            if rev != BACK.get(direction):
                continue
            step = path + [(direction, dest)]
            if dest == goal_key:
                return step
            seen.add(dest)
            queue.append((dest, step))
    return None


def fresh_room():
    h.send("look")
    text = h.console()
    at = text.rfind(">> 'look'")
    return h.plain(text[at:] if at >= 0 else text[-2500:])


# Shop full or not buying: wait and try again. Do not leave the store.
SHOP_WAIT = h.FULL + (
    "not accepting",
    "isn't buying",
    "is not buying",
    "not buying",
)


def keep_sell(name: str) -> bool:
    """Lantern stays in hand. Oil, teas, paper, torch, and weapons stay too."""
    low = name.lower()
    if "lantern" in low:
        return True
    keep = (
        "torch", "oil", "mustard", "tea", "lilac", "pearlescent", "paper",
        "sabre", "scabbard", "loop", "club", "large bronze", "collector",
        "dictionary", "receipt",
    )
    if portable_gold(name):
        return True
    return any(word in low for word in keep)


PORTABLE_GOLD = (
    "gold ring", "gold necklace", "gold bracelet", "gold medallion",
    "gold earring", "gold earrings", "gold chain", "gold pendant",
    "gold amulet", "gold jewel",
)


def portable_gold(name: str) -> bool:
    """Small gold jewelry kept for later exchange. Heavy gold chests are not kept."""
    low = name.lower()
    if "gold-bound" in low or "gold bound" in low or "chest" in low:
        return False
    if any(word in low for word in PORTABLE_GOLD):
        return True
    return "gold" in low and any(
        word in low
        for word in ("ring", "necklace", "bracelet", "medallion", "earring", "pendant", "amulet")
    )


def sell_label(name: str) -> str:
    """'sell cotton trousers' matches. 'sell worn cotton trousers' does not."""
    return re.sub(r"^worn\s+", "", name, flags=re.I)


COUNT_WORDS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12,
}


def parse_stacks(text: str, marker: str) -> list[tuple[int, bool, str]]:
    """Return (count, is_pair, name) from a backpack or Carrying list."""
    blob = h.plain(text)
    low = blob.lower()
    at = low.rfind(marker)
    if at < 0:
        return []
    blob = blob[at:]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    colon = blob.find(":")
    blob = blob[colon + 1:] if colon >= 0 else blob
    blob = re.split(r"(?i)\bit is\b|your purse", blob, maxsplit=1)[0]
    blob = " ".join(blob.split()).replace(" and ", ", ")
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
        elif first.lower() in COUNT_WORDS:
            count = COUNT_WORDS[first.lower()]
            raw = rest
        pairs = bool(re.match(r"(?i)pairs? of\s+", raw))
        name = re.sub(r"(?i)^pairs? of\s+", "", raw)
        name = sell_label(name)
        if name:
            stacks.append((count, pairs, name))
    return stacks


def stack_get(count: int, pairs: bool, label: str) -> str:
    if pairs and count > 1:
        return f"get {count} pairs of {label} from backpack"
    if count > 1:
        return f"get {count} {label} from backpack"
    if pairs:
        return f"get {label} from backpack"
    return f"get {label} from backpack"


def stack_sell(count: int, pairs: bool, label: str) -> str:
    if pairs and count > 1:
        return f"sell {count} pairs of {label}"
    if count > 1:
        return f"sell {count} {label}"
    return f"sell {label}"


def stack_put(count: int, pairs: bool, label: str) -> str:
    if pairs and count > 1:
        return f"put {count} pairs of {label} in backpack"
    if count > 1:
        return f"put {count} {label} in backpack"
    return f"put {label} in backpack"


def latest(marker: str) -> str:
    """Only the reply to the command just sent. Older inventory lines stay in the log."""
    text = h.console()
    at = text.rfind(marker)
    return text[at:] if at >= 0 else ""


def offer(label: str) -> str:
    """Sell one name. A What? is a miss, not a sale, and is not tried again."""
    sold = h.send(f"sell {label}")
    text = sold.lower()
    if "what?" in text and not label.startswith("pair of "):
        sold = h.send(f"sell pair of {label}")
        text = sold.lower()
    return text


def missed(text: str) -> bool:
    return "what?" in text or "cannot find" in text or "no match" in text


def sell_loot() -> None:
    """Sell unkept backpack loot one stack at a time."""
    if h.loot_blocked():
        return
    h.with_club_away(_sell_loot_now)


def _sell_loot_now() -> None:
    h.sell_stacks()
    print("SOLD", flush=True)


COUNT_STOCK = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}


def purse_pence(text: str) -> int:
    """Ankh-Morpork purse total in pence. Other currencies are ignored."""
    low = h.plain(text).lower()
    at = low.rfind("your purse contains")
    if at < 0:
        return 0
    blob = low[at:]
    total = 0
    for count, unit, worth in (
        (r"(\d+|one)", "ten-dollars?", 1000),
        (r"(\d+|one)", "dollars?", 100),
        (r"(\d+|one)", "half-dollars?", 50),
        (r"(\d+|one)", "ten-pence", 10),
        (r"(\d+|one)", "pence", 1),
    ):
        match = re.search(count + r" ankh-morpork " + unit, blob)
        if not match:
            continue
        raw = match.group(1)
        n = 1 if raw == "one" else int(raw)
        total += n * worth
    return total


def item_price_pence(text: str, label: str) -> int:
    """Price of one listed item from a browse reply, in pence."""
    low = h.plain(text).lower()
    name = re.escape(label.lower())
    match = re.search(name + r" costs a\$(\d+)(?:\.(\d+))?", low)
    if match:
        dollars = int(match.group(1))
        frac = (match.group(2) or "0").ljust(2, "0")[:2]
        return dollars * 100 + int(frac)
    match = re.search(name + r" costs (\d+)p\b", low)
    if match:
        return int(match.group(1))
    match = re.search(r"costs a\$(\d+)(?:\.(\d+))?", low)
    if match:
        dollars = int(match.group(1))
        frac = (match.group(2) or "0").ljust(2, "0")[:2]
        return dollars * 100 + int(frac)
    match = re.search(r"costs (\d+)p\b", low)
    if match:
        return int(match.group(1))
    return 0


def listed_gold(text: str) -> list[tuple[int, str]]:
    """Portable gold items and stock counts from a shop list."""
    found = []
    for raw in h.plain(text).splitlines():
        line = " ".join(raw.lower().split()).rstrip(".")
        if not portable_gold(line):
            continue
        stock = 1
        label = line
        if line.startswith("a large selection of "):
            stock = 20
            label = line[len("a large selection of "):]
        elif line.startswith("our very last "):
            stock = 1
            label = line[len("our very last "):]
        else:
            match = re.match(
                r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(.+)",
                line,
            )
            if match:
                raw_n = match.group(1)
                stock = int(raw_n) if raw_n.isdigit() else COUNT_STOCK.get(raw_n, 1)
                label = match.group(2)
        label = re.sub(r"^(?:a|an|pair of|pairs of)\s+", "", label).strip()
        if label.endswith("s") and not label.endswith("ss") and stock != 1:
            # Keep the shop noun. buy 2 gold rings needs the plural the list used.
            pass
        if portable_gold(label) and label not in [item[1] for item in found]:
            found.append((stock, label))
    # Gold rings first, then the other portable gold.
    found.sort(key=lambda item: (0 if "gold ring" in item[1] else 1, item[1]))
    return found


def listed_offers(text: str) -> list[tuple[int, str, str]]:
    """Shop stock as (count, buy name, browse name). Count 0 means a large selection."""
    offers = []
    blob = h.plain(text)
    low = blob.lower()
    at = low.find("you find on offer")
    if at < 0:
        return offers
    for raw in blob[at:].splitlines()[1:]:
        line = " ".join(raw.split()).rstrip(".")
        folded = line.lower()
        if not line or folded.startswith("list from") or folded.startswith(">>"):
            continue
        if folded == ">" or folded.startswith("> "):
            break
        stock = 1
        label = folded
        if folded.startswith("a large selection of "):
            stock = 0
            label = folded[len("a large selection of "):]
        elif folded.startswith("our very last "):
            label = folded[len("our very last "):]
        else:
            match = re.match(
                r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(.+)",
                folded,
            )
            if not match:
                continue
            raw_n = match.group(1)
            stock = int(raw_n) if raw_n.isdigit() else COUNT_STOCK.get(raw_n, 1)
            label = match.group(2)
        label = re.sub(r"^(?:a|an)\s+", "", label).strip()
        if not label or label in [item[1] for item in offers]:
            continue
        browse = re.sub(r"^(?:pairs?|sets?) of\s+", "", label).strip()
        offers.append((stock, label, browse or label))
    return offers


def browse_price(label: str) -> tuple[int, str]:
    """Unit price in pence, and the name browse accepted."""
    names = [label]
    bare = re.sub(r"^worn\s+", "", label)
    if bare != label:
        names.append(bare)
    if label.endswith("s") and not label.endswith("ss"):
        names.append(label[:-1])
    # "and" is a parser break, so a plain browse can look up only the first word.
    if " and " in label:
        names.insert(0, f'"{label}"')
    for name in names:
        priced = h.send(f"browse {name}")
        price = item_price_pence(priced, name.strip('"'))
        if price > 0:
            return price, name
        if "cannot find" in priced.lower() and not name.startswith('"'):
            priced = h.send(f'browse "{name}"')
            price = item_price_pence(priced, name)
            if price > 0:
                return price, name
    return 0, label


def buy_command(count: int, label: str) -> str:
    if count <= 1:
        return f"buy {label}"
    if label.endswith("s"):
        return f"buy {count} {label}"
    return f"buy {count} {label}s"


def sell_back(count: int, label: str) -> None:
    """Sell the bought stack. Wait if the shop is full."""
    browse = re.sub(r"^(?:pairs?|sets?) of\s+", "", label).strip() or label
    pairs = label.startswith("pair of ") or label.startswith("pairs of ")
    sold_name = browse if pairs or count <= 1 or browse.endswith("s") else browse + "s"
    command = stack_sell(count, pairs, sold_name)
    for _ in range(8):
        sold = h.send(command).lower()
        if missed(sold) or "not enough" in sold:
            sold = h.send(f"sell {browse}").lower()
        if any(word in sold for word in SHOP_WAIT):
            h.status("shop not buying, waiting")
            time.sleep(60)
            continue
        if "you sell" in sold:
            h.send("inv", timeout=20)
            left = [
                name for name in h.carried_items(latest(">> 'inv'"))
                if browse in sell_label(name) or sell_label(name) in browse
            ]
            if left:
                command = f"sell {browse}"
                continue
            h.status(f"sold back {count} {label}")
            return
        break
    h.status(f"sell back failed {label}")
    h.send("inv", timeout=20)
    for name in h.carried_items(latest(">> 'inv'")):
        if browse in sell_label(name) or sell_label(name) in browse:
            h.send(f"put {sell_label(name)} in backpack")


OVER_FIVE = 500  # Ankh-Morpork pence. Buy the first stock item priced above $5.


def buy_back_stack() -> None:
    """After a loot sale, buy the first stock item over $5 and sell it back."""
    offers = listed_offers(h.send("list"))
    if not offers:
        h.status("no shop stock")
        return
    chosen = None
    for stock, label, browse in offers:
        price, used = browse_price(browse)
        if price > OVER_FIVE:
            chosen = (price, stock, label, used)
            break
    if chosen is None:
        h.status("no stock over $5")
        return
    price, stock, label, _used = chosen
    h.send("inv", timeout=20)
    purse = purse_pence(latest(">> 'inv'"))
    can = purse // price if price else 0
    if stock <= 0:
        want = min(20, can)
    else:
        want = min(stock, can)
    if want <= 0:
        h.status(f"cannot afford {label}")
        return
    bought = h.send(buy_command(want, label)).lower()
    if "you buy" not in bought and "you pay" not in bought:
        bought = h.send(f"buy {label}").lower()
        want = 1
    if "you buy" not in bought and "you pay" not in bought:
        h.status(f"buy failed {label}")
        return
    h.status(f"bought {want} {label} at {price}p")
    sell_back(want, label)


def buy_portable_gold() -> None:
    """Spend shop money on gold rings and similar portable gold. Do not sell them."""
    listed = h.send("list")
    offers = listed_gold(listed)
    # A short list can omit gold rings the shop will still sell.
    if not any("gold ring" in label for _, label in offers):
        offers.insert(0, (0, "gold ring"))
    if not offers:
        h.status("no portable gold")
        return
    bought_any = False
    for stock, label in offers:
        priced = h.send(f"browse {label}")
        price = item_price_pence(priced, label)
        if price <= 0:
            # Plural list names can miss browse. Try the singular ring/necklace form.
            singular = label[:-1] if label.endswith("s") else label
            if singular != label:
                priced = h.send(f"browse {singular}")
                price = item_price_pence(priced, singular)
                if price > 0:
                    label = singular
        if price <= 0:
            h.status(f"gold price unknown {label}")
            continue
        if stock <= 0:
            bought_n = 0
            while bought_n < 40:
                h.send("inv", timeout=20)
                if purse_pence(latest(">> 'inv'")) < price:
                    break
                bought = h.send("buy gold ring")
                low = bought.lower()
                if "you buy" not in low and "you pay" not in low:
                    break
                bought_n += 1
                bought_any = True
            if bought_n:
                h.status(f"bought {bought_n} gold ring")
            continue
        h.send("inv", timeout=20)
        can = purse_pence(latest(">> 'inv'")) // price
        want = min(stock, can)
        if want <= 0:
            continue
        if want == 1:
            cmd = f"buy {label}"
        elif label.endswith("s"):
            cmd = f"buy {want} {label}"
        else:
            cmd = f"buy {want} {label}s"
        bought = h.send(cmd)
        low = bought.lower()
        if "you buy" not in low and "you pay" not in low:
            bought = h.send(f"buy {label}")
            low = bought.lower()
        if "you buy" not in low and "you pay" not in low:
            h.status(f"gold buy failed {label}")
            continue
        bought_any = True
        h.status(f"bought {want} {label}")
    if not bought_any:
        return
    h.wear_gold_rings()
    h.send("inv", timeout=20)
    for name in h.carried_items(latest(">> 'inv'")):
        if portable_gold(name) and not h.gold_ring_name(name):
            h.send(f"put {name} in backpack")



COMPASS = (
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west",
)


def room_body(room: str) -> str:
    """The room's own paragraph, before the obvious-exit line."""
    low = room.lower()
    exit_at = low.rfind("obvious exit")
    if exit_at < 0:
        return ""
    start = low.rfind("\n\n", 0, exit_at)
    return low[start + 2 if start >= 0 else 0:exit_at]


def in_gen_store(room: str) -> bool:
    """Inside a general store. A street that only mentions one is not inside."""
    body = room_body(room)
    if not body or "second-hand" in body or "second hand" in body:
        return False
    if "quaint store" not in body and "general store" not in body:
        return False
    return (
        "counter" in body
        or "shopkeeper" in body
        or "cabinet" in body
        or "for sale" in body
    )


def store_exit(room: str) -> str:
    """One printed exit into a general store named in this street paragraph."""
    if in_gen_store(room):
        return ""
    body = room_body(room)
    if not body:
        return ""
    found = h.exits_of(room)
    for part in re.split(r"[.;]", body):
        if "second-hand" in part or "second hand" in part:
            continue
        if "general store" not in part and "quaint store" not in part:
            continue
        hits = [d for d in COMPASS if re.search(rf"\b{d}\b", part) and d in found]
        if len(hits) == 1:
            return hits[0]
    return ""


def sell_if_store(room: str) -> bool:
    """Step into a general store, sell, and return. Already inside: sell and leave.

    Does not fight the shopkeeper. Returns True when the character moved.
    """
    door = store_exit(room)
    if door:
        h.status(f"gen store {door}")
        chunk = h.send(door)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            return False
        room = fresh_room()
    if not in_gen_store(room):
        return bool(door)
    sell_loot()
    found = h.exits_of(fresh_room())
    back = BACK.get(door) if door else ""
    if back and back in found:
        h.send(back)
    elif len(found) == 1:
        h.send(found[0])
    return True


def in_filigree_store() -> bool:
    """True only inside the quaint store. Filigree Street mentions it from outside."""
    text = h.console()
    at = text.rfind(">> 'look'")
    tail = text[at:] if at >= 0 else ""
    low = h.plain(tail).lower()
    exit_at = low.rfind("obvious exit")
    if exit_at < 0:
        return False
    start = low.rfind("\n\n", 0, exit_at)
    room = low[start + 2 if start >= 0 else 0:exit_at]
    return (
        "quaint store" in room
        and "counter" in room
        and h.exits_of(tail) == ["north"]
    )


def hunt(start: int = 0):
    steps = load()
    done = list(steps[:start])
    visited = {key_of(START)}
    for _direction, note in done:
        if note:
            visited.add(key_of(note))
    last = done[-1][0] if done else ""
    i = start
    while i < len(steps):
        step, _note = steps[i]
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        here = key_of(g.name_room(room) or room)
        visited.add(here)
        ids = h.living_ids(room)
        pair = h.hp_pair(h.console()[-4000:])
        if h.below_70(pair):
            h.status(f"hp under 70 {pair[0]}/{pair[1]}")
            ended = "bail"
        elif ids and "troll" in ids[0].lower():
            h.status(f"skip {ids[0]}")
            ended = None
        else:
            ended = h.fight_room(room)
        if ended == "bail":
            trio = [steps[i + n][0] for n in range(3) if i + n < len(steps)]
            found = h.exits_of(fresh_room())
            if trio and trio[0] not in found:
                h.halt(f"bail step {i + 1} {trio[0]} not an exit {found}")
            taken = h.route_retreat(trio)
            for step in taken:
                done.append(steps[i])
                last = step
                i += 1
                print(f"{i} {step} bail", flush=True)
            continue
        found = h.exits_of(room)
        low = room.lower()
        # East off the eastern edge enters the Emporium. West off the centre
        # enters Unseen University. Both were stored as if they crossed the square.
        if (
            step == "east"
            and "eastern edge" in low
            and "sator" in low
        ) or (
            step == "west"
            and "this is the centre of sator square" in low
            and "unseen university" in low
        ):
            h.halt(f"saved step {i + 1} {step} leaves the square")
        if "hallway of the magical supplies" in low or "entrance hall of the magical supplies" in low:
            if "west" in found:
                h.send("west")
                h.halt("left the emporium; route step was not a street")
            h.halt("inside the emporium")
        if store_exit(room) and store_exit(room) != step:
            if sell_if_store(room):
                room = fresh_room()
                found = h.exits_of(room)
        if step not in found:
            goal = key_of(START)
            path = repair(here, goal, visited, last)
            if not path:
                h.halt(f"no forward repair at {i + 1} exits={found}")
            steps = done + [(direction, dest[:180]) for direction, dest in path]
            save(steps)
            h.status(f"repaired from {i + 1} remaining {len(path)}")
            print(f"REPAIR {len(path)}", flush=True)
            i = len(done)
            continue
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        done.append(steps[i])
        last = step
        i += 1
        print(f"{i} {step}", flush=True)
        if in_gen_store(fresh_room()):
            sell_loot()
    print("CIRCUIT DONE")
    low = h.plain(h.latest_room(h.console())).lower()
    if "robert hatchett" in low or "entrance to the headquarters" in low:
        import _raise
        _raise.main()
        print("TRAINED")
        return True
    return False


if __name__ == "__main__":
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if start:
        h.wait_kill("troll", h.console()[-1500:])
        h.sheathe_cutlasses()
        h.loot_corpse()
    hunt(start)
