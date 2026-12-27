"""Room pixel coordinates from the Kefka maps shown at dw.daftjunk.com/show.php.

Each street room is a 10x10 outlined circle. Each shop, house, and inset room
is an 8x8 square. Coordinates are pixel centres, origin top left, matching the
show page maps.
"""
from __future__ import annotations

import html
import os
import re
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
MAP_DIR = os.path.join(ROOT, "daftjunk")
BASE = "https://dw.daftjunk.com/"
MAPS = (
    "Ankh-Morpork",
    "Bes_Pelargic",
    "Djelibeybi",
    "Ramtops",
    "Genua",
    "Sto_Lat",
)

# 10x10 circle. 1 = outline, 0 = interior.
CIRCLE = (
    "...####...",
    ".########.",
    ".##....##.",
    "##......##",
    "##......##",
    "##......##",
    "##......##",
    ".##....##.",
    ".########.",
    "...####...",
)

WATER = {
    (165, 206, 247),
    (132, 181, 255),
    (156, 222, 255),
    (115, 189, 255),
    (189, 255, 255),
}
LABEL_GREY = {(132, 132, 132), (198, 198, 198), (214, 214, 214)}


def map_path(name: str) -> str:
    return os.path.join(MAP_DIR, name + ".png")


def shop_path(name: str) -> str:
    return os.path.join(MAP_DIR, "shop_links_" + name + ".html")


def ensure_files() -> None:
    os.makedirs(MAP_DIR, exist_ok=True)
    for name in MAPS:
        path = map_path(name)
        if not os.path.exists(path) or os.path.getsize(path) < 1000:
            urllib.request.urlretrieve(BASE + name + ".png", path)
        sp = shop_path(name)
        if not os.path.exists(sp) or os.path.getsize(sp) < 500:
            urllib.request.urlretrieve(BASE + "shop_links.php?city=" + name, sp)


def _white(p) -> bool:
    return p[0] > 245 and p[1] > 245 and p[2] > 245


def find_circles(im: Image.Image) -> list[tuple[int, int, tuple[int, int, int]]]:
    pix = im.load()
    w, h = im.size
    found = []
    outline = [(x, y) for y, row in enumerate(CIRCLE) for x, ch in enumerate(row) if ch == "#"]
    interior = [(x, y) for y, row in enumerate(CIRCLE) for x, ch in enumerate(row) if ch == "."]
    for y in range(0, h - 9):
        for x in range(0, w - 9):
            colors = {}
            ok = True
            for dx, dy in outline:
                p = pix[x + dx, y + dy]
                if _white(p):
                    ok = False
                    break
                colors[p] = colors.get(p, 0) + 1
            if not ok:
                continue
            ring, n = max(colors.items(), key=lambda kv: kv[1])
            if n < 28:
                continue
            # Interior must not be the ring colour. A filled letter fails this.
            # A street circle can still have road pixels crossing the middle.
            bad = 0
            for dx, dy in interior:
                if pix[x + dx, y + dy] == ring:
                    bad += 1
            limit = 10 if n == len(outline) and ring == (0, 0, 0) else 2
            if bad > limit:
                continue
            if limit > 2:
                stained = False
                for dx, dy in interior:
                    p = pix[x + dx, y + dy]
                    if p != ring and not _white(p):
                        stained = True
                        break
                if stained:
                    continue
            found.append((x + 4, y + 4, ring))
    return found


def find_squares(im: Image.Image) -> list[tuple[int, int, tuple[int, int, int]]]:
    pix = im.load()
    w, h = im.size
    raw = []
    for y in range(0, h - 7):
        for x in range(0, w - 7):
            counts = {}
            white = 0
            for dy in range(8):
                for dx in range(8):
                    p = pix[x + dx, y + dy]
                    if _white(p):
                        white += 1
                    else:
                        counts[p] = counts.get(p, 0) + 1
            if white > 4 or not counts:
                continue
            color, n = max(counts.items(), key=lambda kv: kv[1])
            if n < 24:
                continue
            if color in WATER or color == (0, 0, 0):
                continue
            # Label text is grey and does not fill an 8x8 block.
            if color in LABEL_GREY and n < 40:
                continue
            raw.append((x, y, color, n))
    # Keep a square when it does not overlap a stronger neighbour.
    raw.sort(key=lambda r: -r[3])
    kept = []
    for x, y, color, n in raw:
        if any(abs(x - kx) < 6 and abs(y - ky) < 6 for kx, ky, _c, _n in kept):
            continue
        kept.append((x, y, color, n))
    return [(x + 3, y + 3, color) for x, y, color, _n in kept]


def parse_shops(name: str) -> list[dict]:
    text = open(shop_path(name), encoding="latin1").read()
    shops = []
    for m in re.finditer(
        r'<area shape="rect" coords="([^"]+)"[^>]*showBox\((\d+),\s*\'(\w+)\'\)"[^>]*title="([^"]*)"',
        text,
        flags=re.I,
    ):
        nums = [int(v) for v in re.findall(r"\d+", m.group(1))]
        if len(nums) != 4:
            continue
        x1, y1, x2, y2 = nums
        shops.append(
            {
                "shop_id": int(m.group(2)),
                "kind": m.group(3),
                "name": html.unescape(m.group(4)),
                "x1": min(x1, x2),
                "y1": min(y1, y2),
                "x2": max(x1, x2),
                "y2": max(y1, y2),
            }
        )
    return shops


def rooms_for(name: str) -> list[dict]:
    im = Image.open(map_path(name)).convert("RGB")
    circles = find_circles(im)
    squares = find_squares(im)
    rooms = []
    for x, y, color in circles:
        rooms.append({"map": name, "x": x, "y": y, "kind": "circle", "color": color, "name": None, "shop_id": None})
    for x, y, color in squares:
        # A square whose centre sits inside a detected circle is the circle fill, not a room.
        if any(abs(x - cx) <= 3 and abs(y - cy) <= 3 for cx, cy, _ring in circles):
            continue
        rooms.append({"map": name, "x": x, "y": y, "kind": "square", "color": color, "name": None, "shop_id": None})
    shops = parse_shops(name)
    for shop in shops:
        cx = (shop["x1"] + shop["x2"]) // 2
        cy = (shop["y1"] + shop["y2"]) // 2
        best = None
        best_d = 99
        for room in rooms:
            d = abs(room["x"] - cx) + abs(room["y"] - cy)
            if d < best_d:
                best_d = d
                best = room
        if best is not None and best_d <= 8:
            if best["name"] is None:
                best["name"] = shop["name"]
                best["shop_id"] = shop["shop_id"]
        else:
            rooms.append(
                {
                    "map": name,
                    "x": cx,
                    "y": cy,
                    "kind": "shop",
                    "color": None,
                    "name": shop["name"],
                    "shop_id": shop["shop_id"],
                }
            )
    rooms.sort(key=lambda r: (r["y"], r["x"]))
    return rooms


def color_text(color) -> str | None:
    if not color:
        return None
    return "%d,%d,%d" % color


def save_rooms(name: str, rooms: list[dict]) -> int:
    """Replace one map's stored coordinates with the detector output."""
    import disc_db

    disc_db.ensure()
    rows = []
    seen = set()
    for room in rooms:
        key = (int(room["x"]), int(room["y"]))
        if key in seen:
            continue
        seen.add(key)
        rows.append(
            (
                name,
                key[0],
                key[1],
                room["kind"],
                room.get("name"),
                room.get("shop_id"),
            )
        )
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("DELETE FROM dbo.daftjunk_room WHERE map_name = ?", name)
        cur.executemany(
            """
            INSERT INTO dbo.daftjunk_room (map_name, x, y, kind, name, shop_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        con.commit()
    return len(rows)


def load_rooms(name: str) -> list[dict]:
    """Stored coordinates for one map."""
    import disc_db

    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT x, y, kind, name, shop_id
            FROM dbo.daftjunk_room
            WHERE map_name = ?
            ORDER BY y, x
            """,
            name,
        )
        return [
            {
                "map": name,
                "x": int(row[0]),
                "y": int(row[1]),
                "kind": row[2],
                "name": row[3],
                "shop_id": row[4],
            }
            for row in cur.fetchall()
        ]


def fill_all() -> dict[str, int]:
    """Detect every map and store every room coordinate."""
    ensure_files()
    counts = {}
    for name in MAPS:
        rooms = rooms_for(name)
        counts[name] = save_rooms(name, rooms)
        print(f"{name}: detected {len(rooms)} stored {counts[name]}", flush=True)
    return counts
