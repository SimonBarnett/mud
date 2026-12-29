"""Item hunt: visit city shops that might sell the named items.

Go wakes the agent with the item names. The walker builds the city vendor
list, waits for the agent to confirm the route, then hunts between shops.
Each shop arrival wakes the agent to search, save the list, and buy.
When every item is found, or no vendor remains, the hunt returns to the
selected trainer. This script sends Discworld commands while walking.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import time
from pathlib import Path

import disc_db
import hunt_loop as h
import quow_map
import reset_routes
import ritual_stall

ROOT = Path(__file__).resolve().parent
STOP = ROOT / "itemhunt.stop"
WAIT = ROOT / "item-hunt-wait.json"
GO = ROOT / "item-hunt-go.json"
PLAN = ROOT / "item-hunt-plan.json"
REQUEST = ROOT / "item-hunt-request.json"
LOG = ROOT / "itemhunt.log"
PIDFILE = ROOT / "itemhunt.pid"
VISITED = ROOT / "item-hunt-visited.json"

CITY_MAPS = {
    "Ankh-Morpork": (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 51, 61),
    "Bes Pelargic": (17, 18, 19, 20, 52),
    "Klatch": (17, 18, 19, 20, 31, 48, 52),
    "Djelibeybi": (23, 24),
    "Ephebe": (25, 26, 60),
    "Genua": (27, 28),
    "Sto Lat": (39, 40, 41, 42),
    "Sto-Lat": (39, 40, 41, 42),
    "Lancre": (32, 38),
    "Ramtops": (38,),
}
MAP_CITY = {}
for _city, _maps in CITY_MAPS.items():
    if _city == "Sto-Lat":
        continue
    for _map_id in _maps:
        MAP_CITY.setdefault(_map_id, _city)

PALACE_LOBBY = "d5b54f04904f81f73dbec4da0bd5d263b3910d77"
SALE_WORDS = (
    "shop",
    "store",
    "shoppe",
    "emporium",
    "stall",
    "smithy",
    "armoury",
    "armory",
    "boutique",
    "tailor",
    "market",
)
NOT_SALE = (
    "outside",
    "storeroom",
    "store room",
    "office",
    "corridor",
    "bedroom",
    "hallway",
    "entrance hall",
    "foyer",
    "landing",
    "above",
    "flat",
    "binding room",
    "machinery",
)
# These rooms are how a walk leaves the city. Other cities speak other
# languages and use other money, and the way back is not reliable.
LEAVE_CITY = (
    "magical transport",
    "transport stall",
)
OUTSIDE_TEXT = (
    "sto plains",
    "bleak prospect",
)


def log(line: str) -> None:
    print(line, flush=True)
    ritual_stall.note(line)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def stopped() -> bool:
    return STOP.exists()


def check_stop() -> None:
    if stopped():
        log("HALT cancel")
        raise SystemExit(0)


def parse_items(text: str) -> list[str]:
    found = []
    for part in (text or "").split(","):
        name = " ".join(part.split())
        if name and name.lower() not in {item.lower() for item in found}:
            found.append(name)
    return found


def item_matches(wanted: str, label: str) -> bool:
    want = " ".join((wanted or "").lower().split())
    got = " ".join((label or "").lower().split())
    if not want or not got:
        return False
    return want in got or got in want


def city_for_map(map_id: int | None) -> str:
    if map_id is not None and int(map_id) in MAP_CITY:
        return MAP_CITY[int(map_id)]
    return reset_routes.city_key()


def maps_for_city(city: str) -> tuple[int, ...]:
    if city in CITY_MAPS:
        return CITY_MAPS[city]
    folded = city.replace("-", " ").lower()
    for name, maps in CITY_MAPS.items():
        if name.replace("-", " ").lower() == folded:
            return maps
    return CITY_MAPS.get("Ankh-Morpork", (1,))


def sale_room(short: str, room_type: str, player: bool, stocked: bool) -> bool:
    if player or stocked:
        return True
    low = (short or "").lower()
    if (room_type or "") != "inside":
        return False
    if any(word in low for word in NOT_SALE):
        return False
    return any(re.search(rf"\b{re.escape(word)}\b", low) for word in SALE_WORDS)


def quow_rows(city: str) -> list[dict]:
    maps = maps_for_city(city)
    marks = ",".join("?" * len(maps))
    con = sqlite3.connect(quow_map.DB_PATH)
    try:
        rooms = con.execute(
            f"""
            SELECT room_id, map_id, room_short, room_type
            FROM rooms
            WHERE map_id IN ({marks})
            """,
            maps,
        ).fetchall()
        stock: dict[str, list[tuple[str, str]]] = {}
        for room_id, item_name, price in con.execute(
            f"""
            SELECT s.room_id, s.item_name, s.sale_price
            FROM shop_items s
            JOIN rooms r ON r.room_id = s.room_id
            WHERE r.map_id IN ({marks})
            """,
            maps,
        ):
            stock.setdefault(room_id, []).append((item_name or "", price or ""))
    finally:
        con.close()
    found = []
    for room_id, map_id, short, room_type in rooms:
        player = (short or "").strip().lower() == "[player shop]"
        items = stock.get(room_id) or []
        if not sale_room(short or "", room_type or "", player, bool(items)):
            continue
        found.append(
            {
                "room_id": room_id,
                "map_id": int(map_id),
                "name": short or room_id,
                "kind": "player" if player else "npc",
                "stock": items,
            }
        )
    return found


def saved_match(room_id: str, items: list[str]) -> bool:
    try:
        names = disc_db.latest_shop_items(room_id)
    except Exception:
        return False
    return any(item_matches(wanted, name) for wanted in items for name in names)


def might_stock(shop: dict, items: list[str]) -> bool:
    if shop["kind"] == "player":
        return True
    if saved_match(shop["room_id"], items):
        return True
    stock = shop.get("stock") or []
    if stock:
        return any(item_matches(wanted, name) for wanted in items for name, _price in stock)
    return True


def save_quow_lists(city: str, shops: list[dict]) -> None:
    for shop in shops:
        stock = shop.get("stock") or []
        if not stock:
            continue
        rows = [(name, None, price) for name, price in stock]
        disc_db.save_shop_list(
            city,
            shop["room_id"],
            shop["name"],
            shop["kind"],
            "quow",
            rows,
            "",
        )


def leaves_city(name: str) -> bool:
    low = (name or "").lower()
    return any(phrase in low for phrase in LEAVE_CITY)


def room_in_city(room_id: str, city: str) -> bool:
    place = quow_map.place_of(room_id) or {}
    try:
        map_id = int(place.get("map_id"))
    except (TypeError, ValueError):
        return False
    return map_id in maps_for_city(city)


def public_counter(shop: dict) -> dict:
    """Visit the customer side. Behind the counter is not a printed exit."""
    if "behind the counter" not in (shop.get("name") or "").lower():
        return shop
    quow_map.load()
    for _exit_name, dest in quow_map._exits.get(shop["room_id"], {}).items():
        place = quow_map.place_of(dest) or {}
        dest_name = (place.get("name") or "").lower()
        if not dest_name or any(word in dest_name for word in ("behind the counter", "office", "storeroom", "store room")):
            continue
        moved = dict(shop)
        moved["room_id"] = dest
        moved["name"] = place.get("name") or shop["name"]
        return moved
    return shop


def vendors(city: str, items: list[str]) -> list[dict]:
    shops = quow_rows(city)
    save_quow_lists(city, shops)
    kept = []
    seen = set()
    for shop in shops:
        if leaves_city(shop.get("name") or ""):
            continue
        if not room_in_city(shop["room_id"], city):
            continue
        if might_stock(shop, items):
            shop = public_counter(shop)
            if shop["room_id"] in seen:
                continue
            seen.add(shop["room_id"])
            kept.append(shop)
    return kept


def plan_route(start_id: str, shops: list[dict], city: str) -> list[dict]:
    maps = maps_for_city(city)
    left = list(shops)
    order = []
    here = start_id
    while left:
        best = None
        best_len = None
        for shop in left:
            path = quow_map.city_path(here, shop["room_id"], maps)
            if path is None:
                continue
            if best_len is None or len(path) < best_len:
                best = shop
                best_len = len(path)
        if best is None:
            break
        order.append(best)
        left.remove(best)
        here = best["room_id"]
    return order


def trainer_room_id() -> str:
    trainer = reset_routes.trainer_routes()
    if trainer.get("id") == "palace-guard":
        return PALACE_LOBBY
    phrases = [str(phrase).lower() for phrase in trainer.get("trainer_here") or []]
    if not phrases:
        return ""
    quow_map.load()
    best = ""
    best_score = 0
    for room_id, room in quow_map._rooms.items():
        low = str(room.get("name") or "").lower()
        score = sum(1 for phrase in phrases if phrase in low)
        if score > best_score:
            best = room_id
            best_score = score
    return best


def write_json(path: Path, payload: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp.replace(path)


def load_visited(items: list[str]) -> set[str]:
    """Rooms already searched for this item list. A new Go clears the file."""
    data = read_json(VISITED)
    saved = [str(item) for item in data.get("items") or []]
    if [item.lower() for item in saved] != [item.lower() for item in items]:
        return set()
    return {str(room) for room in data.get("rooms") or [] if room}


def save_visited(items: list[str], rooms: set[str]) -> None:
    write_json(VISITED, {"items": items, "rooms": sorted(rooms)})


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def wait_agent(phase: str, detail: dict) -> dict:
    if GO.exists():
        GO.unlink()
    write_json(WAIT, {"phase": phase, **detail})
    log("WAIT agent " + phase)
    while True:
        check_stop()
        if GO.exists():
            payload = read_json(GO)
            try:
                GO.unlink()
            except OSError:
                pass
            log("GO " + phase)
            return payload
        time.sleep(1)


def bind_walker() -> None:
    import _mapgo

    _mapgo.STOPFILE = STOP
    _mapgo.log = log


def current_id() -> str:
    import _mapgo

    fix = _mapgo.current_fix()
    room_id = str(fix.get("room_id") or "")
    if not room_id:
        return ""
    block = ""
    try:
        import daftjunk_minimap

        block = daftjunk_minimap.room_block(_mapgo.console_text())
    except Exception:
        block = ""
    wanted = quow_map.printed_exits(block) if block else set()
    have = quow_map.compass_exits(room_id)
    # A stale follow can land on a neighbour that lacks an exit this look prints.
    if wanted and have and (wanted - have):
        name = ((quow_map.place_of(room_id) or {}).get("name") or "").lower()
        prose = " ".join(block.lower().split())
        if not name or name not in prose:
            return ""
    return room_id


def session_in_room() -> bool:
    """True when the latest console room is after the last logout."""
    text = h.plain(h.console()).lower()
    last_end = max(
        text.rfind("departure lounge"),
        text.rfind("thanks for playing"),
        text.rfind("you idled out"),
    )
    return text.rfind("obvious exit") > last_end


def leave_shop() -> None:
    import _mapgo

    room = _mapgo.look()
    exits = _mapgo.printed_exits(room)
    compass = [step for step in exits if step in _mapgo.COMPASS]
    if compass and not h.in_shop(room):
        return
    leave = _mapgo.leave_exit(room)
    if not leave and "leave" in exits:
        leave = "leave"
    if leave:
        log("leave " + leave)
        _mapgo.step_once(leave)


def stamp_left_city(map_name: str, city: str) -> bool:
    """True when a minimap stamp names a map outside this city."""
    folded = map_name.replace("_", " ").replace("-", " ").lower()
    home = city.replace("-", " ").lower()
    if home and home in folded:
        return False
    if city == "Ankh-Morpork" and (
        folded.startswith("am ")
        or folded
        in {
            "ankh morpork",
            "shades maze",
            "temple of small gods",
            "unseen university",
            "pseudopolis watch house",
        }
    ):
        return False
    foreign = (
        "sto plains",
        "bes pelargic",
        "ephebe",
        "genua",
        "sto lat",
        "djelibeybi",
        "klatch",
        "lancre",
        "ramtops",
        "uberwald",
    )
    return any(name in folded for name in foreign)


def stay_in_city(city: str) -> None:
    """Stop if the live room is outside the city this hunt started in."""
    import _mapgo

    live = current_id()
    if live and not room_in_city(live, city):
        log("FAULT left the city")
        raise SystemExit(2)
    fix = _mapgo.current_fix()
    stamp = str(fix.get("stamp") or "")
    map_name = stamp.split(":")[0].strip()
    if map_name and stamp_left_city(map_name, city):
        log("FAULT left the city")
        raise SystemExit(2)
    try:
        import daftjunk_minimap

        block = daftjunk_minimap.room_block(_mapgo.console_text()).lower()
    except Exception:
        block = ""
    if any(phrase in block for phrase in OUTSIDE_TEXT):
        log("FAULT left the city")
        raise SystemExit(2)


def hunt_to(dest_id: str, city: str) -> None:
    import _mapgo

    check_stop()
    stay_in_city(city)
    here_id = current_id()
    if not room_in_city(dest_id, city):
        log("FAULT destination outside the city")
        raise SystemExit(2)
    path = quow_map.city_path(here_id, dest_id, maps_for_city(city)) if here_id else None
    if path is None:
        log("FAULT no path")
        raise SystemExit(2)
    if any(step.lower().startswith("journey") or step.lower() in {"embark", "disembark", "board"} for step in path):
        log("FAULT path leaves the city")
        raise SystemExit(2)
    dest = quow_map.place_of(dest_id) or {}
    dest_name = dest.get("name") or dest_id
    log(f"HUNT {dest_name} steps={len(path)}")
    log("PLAN " + " ".join(path))
    if not path:
        log("ARRIVED " + dest_name)
        return
    room = _mapgo.look()
    room = _mapgo.keep_horse(room)
    if not h.in_shop(room):
        _mapgo.hunt_here(room)
        room = _mapgo.keep_horse(room)
    for step_no, direction in enumerate(path, start=1):
        check_stop()
        room = _mapgo.keep_horse(room)
        log(f"{step_no} {direction}")
        if direction.lower().startswith("journey") or direction.lower() in {"embark", "disembark", "board"}:
            log("FAULT path leaves the city")
            raise SystemExit(2)
        _mapgo.step_once(direction)
        nxt = _mapgo.quow_neighbour(here_id, direction)
        if nxt:
            here_id = nxt
        room = _mapgo.look()
        live = current_id()
        if live:
            here_id = live
        stay_in_city(city)
        room = _mapgo.keep_horse(room)
        if step_no < len(path) and not h.in_shop(room):
            _mapgo.hunt_here(room)
            room = _mapgo.keep_horse(room)
            stay_in_city(city)
    live = current_id()
    if live and live != dest_id and here_id != dest_id:
        dest_name_low = dest_name.lower()
        live_name = ((quow_map.place_of(live) or {}).get("name") or "").lower()
        counter_side = "behind the counter" in dest_name_low and live_name and "behind the counter" not in live_name
        if not counter_side:
            log("FAULT hunt did not arrive")
            raise SystemExit(2)
    log("ARRIVED " + dest_name)


def offer_rows(text: str) -> list[tuple[str, int | None, str]]:
    import _circhunt

    rows = []
    for stock, label, _browse in _circhunt.listed_offers(text):
        price = ""
        match = re.search(r"\bfor\s+((?:A\$|\$)?\s*[\d.]+)", label, flags=re.I)
        name = label
        if match:
            price = match.group(1).strip()
            name = label[: match.start()].strip()
        count = None if stock == 0 else stock
        rows.append((name, count, price))
    return rows


def category_names(text: str) -> list[str]:
    low = h.plain(text).lower()
    if "categor" not in low and "list each" not in low:
        return []
    names = []
    for raw in h.plain(text).splitlines():
        line = " ".join(raw.split())
        folded = line.lower()
        if not line or folded.startswith((">>", ">", "you ", "your ", "the shop", "please")):
            continue
        if "categor" in folded or "list each" in folded:
            continue
        match = re.match(r"(.+?):\s+\d+\s+different items?\b", line, flags=re.I)
        if not match:
            match = re.match(r"([A-Za-z][A-Za-z0-9 &'/-]{1,40})\s+\d+", line)
        if match:
            names.append(match.group(1).strip())
    return names


def collect_list() -> str:
    chunks = [h.send("list", timeout=25)]
    text = "\n".join(chunks)
    if "you find on offer" not in h.plain(text).lower():
        for category in category_names(text):
            check_stop()
            chunks.append(h.send("list " + category, timeout=25))
    return "\n".join(chunks)


def search_shop(items: list[str]) -> list[str]:
    """List this shop, save the list, and buy each wanted item that is on offer."""
    bind_walker()
    room_id = current_id()
    wait = read_json(WAIT)
    # A backward-only shop prints no compass exit, and a fresh locate can miss it.
    # The hunt already recorded the shop it is waiting in.
    if not room_id and wait.get("phase") == "shop":
        room_id = str(wait.get("room_id") or "")
    place = quow_map.place_of(room_id) or {}
    shop_name = place.get("name") or str(wait.get("shop") or "") or room_id or "shop"
    city = city_for_map(place.get("map_id"))
    kind = "player" if "player shop" in shop_name.lower() else "npc"
    text = collect_list()
    rows = offer_rows(text)
    if not rows:
        # Keep the raw lines that name stock even when the offer parser misses them.
        for raw in h.plain(text).splitlines():
            line = " ".join(raw.split())
            if line and not line.startswith((">>", ">")):
                rows.append((line[:400], None, ""))
    disc_db.save_shop_list(city, room_id or shop_name, shop_name, kind, "live", rows, h.plain(text)[-8000:])
    log(f"LIST saved {shop_name} items={len(rows)}")
    found = []
    plain = h.plain(text).lower()
    for wanted in items:
        hit = ""
        for name, _count, _price in rows:
            if item_matches(wanted, name):
                hit = name
                break
        if not hit and wanted.lower() in plain:
            hit = wanted
        if not hit:
            log("MISSING " + wanted)
            continue
        bought = h.send("buy " + hit, timeout=25)
        low = h.plain(bought).lower()
        if "you buy" in low or "you get" in low or "bought" in low:
            log("BOUGHT " + hit)
            found.append(wanted)
        else:
            log("BUY failed " + hit)
    return found


def planned_shops(shops: list[dict]) -> list[dict]:
    plan = read_json(PLAN)
    rooms = plan.get("rooms") if isinstance(plan.get("rooms"), list) else []
    if not rooms:
        return shops
    by_id = {shop["room_id"]: shop for shop in shops}
    ordered = []
    seen = set()
    for room_id in rooms:
        shop = by_id.get(str(room_id))
        if shop and shop["room_id"] not in seen:
            ordered.append(shop)
            seen.add(shop["room_id"])
    for shop in shops:
        if shop["room_id"] not in seen:
            ordered.append(shop)
    return ordered


def run_hunt(items: list[str]) -> None:
    import _mapgo

    bind_walker()
    log("ITEM HUNT start " + ", ".join(items))
    if not session_in_room():
        log("FAULT not logged in")
        raise SystemExit(2)
    here = current_id()
    if not here:
        _mapgo.look()
        here = current_id()
    if not here:
        log("FAULT no room fix")
        raise SystemExit(2)
    place = quow_map.place_of(here) or {}
    city = city_for_map(place.get("map_id"))
    if not room_in_city(here, city):
        log("FAULT not in the city")
        raise SystemExit(2)
    shops = vendors(city, items)
    route = plan_route(here, shops, city)
    if len(route) < len(shops):
        log(f"SKIP unreachable {len(shops) - len(route)}")
    write_json(
        REQUEST,
        {
            "items": items,
            "city": city,
            "start": here,
            "shops": [
                {"room_id": shop["room_id"], "name": shop["name"], "kind": shop["kind"]}
                for shop in route
            ],
        },
    )
    names = ", ".join(items)
    log(f"ITEM HUNT {names} city={city} shops={len(route)}")
    ritual_stall.wake(
        "itemhunt",
        f"looking for {names} in {city}. {len(route)} stores might stock them",
    )
    wait_agent("plan", {"items": items, "city": city, "shops": len(route)})
    route = planned_shops(route)
    missing = list(items)
    visited = load_visited(items)
    for shop in route:
        check_stop()
        if not missing:
            break
        if shop["room_id"] in visited:
            log("SKIP visited " + shop["name"])
            continue
        if current_id() != shop["room_id"]:
            leave_shop()
            hunt_to(shop["room_id"], city)
        log("SHOP " + shop["name"])
        ritual_stall.wake(
            "itemshop",
            f"search {shop['name']} for {', '.join(missing)}",
        )
        reply = wait_agent(
            "shop",
            {"shop": shop["name"], "room_id": shop["room_id"], "items": missing},
        )
        found = reply.get("found") if isinstance(reply.get("found"), list) else []
        for name in found:
            missing = [item for item in missing if item.lower() != str(name).lower()]
        visited.add(shop["room_id"])
        save_visited(items, visited)
        log("LEFT " + (", ".join(missing) if missing else "none"))
    leave_shop()
    home = trainer_room_id()
    if not home:
        log("FAULT no trainer room")
        raise SystemExit(2)
    if current_id() != home:
        hunt_to(home, city)
    if missing:
        log("DONE itemhunt missing " + ", ".join(missing))
    else:
        log("DONE itemhunt")


def cmd_vendors(text: str) -> None:
    items = parse_items(text)
    if not items:
        print("FAULT no items")
        raise SystemExit(2)
    here = ""
    try:
        import _mapgo

        here = str(_mapgo.current_fix().get("room_id") or "")
    except Exception:
        here = ""
    place = quow_map.place_of(here) or {}
    city = city_for_map(place.get("map_id"))
    shops = vendors(city, items)
    route = plan_route(here, shops, city) if here else shops
    print(f"CITY {city}")
    print(f"ITEMS {', '.join(items)}")
    print(f"SHOPS {len(route)}")
    for shop in route:
        print(f"{shop['kind']}\t{shop['name']}\t{shop['room_id']}")


def cmd_continue(found: list[str]) -> None:
    wait = read_json(WAIT)
    write_json(GO, {"phase": wait.get("phase") or "", "found": found})
    print("CONTINUE " + (wait.get("phase") or "itemhunt"))


def cmd_search() -> None:
    wait = read_json(WAIT)
    request = read_json(REQUEST)
    items = wait.get("items") or request.get("items") or []
    items = [str(item) for item in items]
    if not items:
        print("FAULT no items")
        raise SystemExit(2)
    ritual_stall.note("SEARCH shop")
    found = search_shop(items)
    write_json(GO, {"phase": "shop", "found": found})
    print("FOUND " + (", ".join(found) if found else "none"))


def cmd_lists(text: str) -> None:
    request = read_json(REQUEST)
    city = str(request.get("city") or "")
    for row in disc_db.search_shop_lists(text, city):
        print(
            f"{row['city']}\t{row['shop_name']}\t{row['item_name']}\t{row['price_text']}\t{row['source']}"
        )


def main() -> None:
    args = sys.argv[1:]
    command = (args[0] if args else "run").strip().lower()
    if command == "vendors":
        cmd_vendors(" ".join(args[1:]))
        return
    if command == "continue":
        cmd_continue(parse_items(",".join(args[1:])))
        return
    if command == "search":
        cmd_search()
        return
    if command == "lists":
        cmd_lists(" ".join(args[1:]))
        return
    if command != "run":
        print("FAULT unknown item hunt command")
        raise SystemExit(2)
    items = parse_items(" ".join(args[1:]))
    if not items:
        items = parse_items(", ".join(read_json(REQUEST).get("items") or []))
    if not items:
        print("FAULT no items")
        raise SystemExit(2)
    if STOP.exists():
        STOP.unlink()
    LOG.write_text("", encoding="utf-8")
    PIDFILE.write_text(str(__import__("os").getpid()), encoding="utf-8")
    ritual_stall.begin("itemhunt")
    try:
        run_hunt(items)
        ritual_stall.finish("DONE itemhunt")
    except SystemExit:
        raise
    except Exception:
        import traceback

        log("FAULT crash")
        log(traceback.format_exc())
        raise
    finally:
        if PIDFILE.exists():
            try:
                PIDFILE.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    main()
