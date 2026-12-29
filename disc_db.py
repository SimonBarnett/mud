"""Discworld notes on walrus\\BOB, database disc.

Locations, the exits and items seen there, routes, and hunts.
"""
import pyodbc

SERVER = "walrus,14333"
def _conn(db: str) -> str:
    return (
        "DRIVER={SQL Server};"
        f"SERVER={SERVER};DATABASE={db};Trusted_Connection=yes;"
    )


def connect(db: str = "disc"):
    return pyodbc.connect(_conn(db), autocommit=False)


def ensure() -> None:
    master = pyodbc.connect(_conn("master"), autocommit=True)
    cur = master.cursor()
    cur.execute("IF DB_ID('disc') IS NULL CREATE DATABASE disc")
    master.close()
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            IF OBJECT_ID('dbo.location') IS NULL
            CREATE TABLE dbo.location (
                location_id int IDENTITY PRIMARY KEY,
                name nvarchar(200) NOT NULL UNIQUE,
                notes nvarchar(max) NULL,
                updated_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.location_exit') IS NULL
            CREATE TABLE dbo.location_exit (
                from_location_id int NOT NULL REFERENCES dbo.location(location_id),
                direction nvarchar(20) NOT NULL,
                to_name nvarchar(200) NULL,
                confirmed bit NOT NULL DEFAULT 1,
                PRIMARY KEY (from_location_id, direction)
            );
            IF OBJECT_ID('dbo.location_item') IS NULL
            CREATE TABLE dbo.location_item (
                location_id int NOT NULL REFERENCES dbo.location(location_id),
                item_name nvarchar(200) NOT NULL,
                kind nvarchar(40) NOT NULL,
                PRIMARY KEY (location_id, item_name, kind)
            );
            IF OBJECT_ID('dbo.route') IS NULL
            CREATE TABLE dbo.route (
                route_id int IDENTITY PRIMARY KEY,
                name nvarchar(200) NOT NULL UNIQUE,
                purpose nvarchar(400) NULL
            );
            IF OBJECT_ID('dbo.route_step') IS NULL
            CREATE TABLE dbo.route_step (
                route_id int NOT NULL REFERENCES dbo.route(route_id),
                step_no int NOT NULL,
                direction nvarchar(20) NOT NULL,
                note nvarchar(400) NULL,
                PRIMARY KEY (route_id, step_no)
            );
            IF OBJECT_ID('dbo.hunt') IS NULL
            CREATE TABLE dbo.hunt (
                hunt_id int IDENTITY PRIMARY KEY,
                name nvarchar(200) NOT NULL UNIQUE,
                route_id int NULL REFERENCES dbo.route(route_id),
                notes nvarchar(max) NULL
            );
            IF OBJECT_ID('dbo.shop_refuse') IS NULL
            CREATE TABLE dbo.shop_refuse (
                item_name nvarchar(200) NOT NULL PRIMARY KEY,
                shop_kind nvarchar(40) NOT NULL,
                notes nvarchar(400) NULL
            );
            IF OBJECT_ID('dbo.place') IS NULL
            CREATE TABLE dbo.place (
                place_id int IDENTITY PRIMARY KEY,
                place_key nvarchar(64) NOT NULL UNIQUE,
                street_name nvarchar(120) NOT NULL,
                minimap nvarchar(max) NOT NULL,
                exits nvarchar(200) NOT NULL,
                brief nvarchar(240) NULL,
                is_store bit NOT NULL DEFAULT 0,
                notes nvarchar(400) NULL,
                updated_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.place_exit') IS NULL
            CREATE TABLE dbo.place_exit (
                from_place_id int NOT NULL REFERENCES dbo.place(place_id),
                direction nvarchar(20) NOT NULL,
                to_place_id int NOT NULL REFERENCES dbo.place(place_id),
                seen_count int NOT NULL DEFAULT 1,
                PRIMARY KEY (from_place_id, direction, to_place_id)
            );
            IF OBJECT_ID('dbo.sale_price') IS NULL
            CREATE TABLE dbo.sale_price (
                sale_price_id int IDENTITY PRIMARY KEY,
                item_name nvarchar(200) NOT NULL,
                item_count int NOT NULL,
                total_pence int NULL,
                price_text nvarchar(300) NOT NULL,
                sold_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.room_map') IS NULL
            CREATE TABLE dbo.room_map (
                room_map_id int IDENTITY PRIMARY KEY,
                fingerprint nvarchar(64) NOT NULL UNIQUE,
                street_name nvarchar(120) NULL,
                minimap nvarchar(max) NOT NULL,
                exits nvarchar(200) NULL,
                brief nvarchar(240) NULL,
                seen_count int NOT NULL DEFAULT 1,
                updated_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.location_map') IS NULL
            CREATE TABLE dbo.location_map (
                location_id int NOT NULL PRIMARY KEY REFERENCES dbo.location(location_id),
                map_name nvarchar(40) NOT NULL,
                x int NULL,
                y int NULL,
                kind nvarchar(20) NULL,
                source_url nvarchar(200) NOT NULL,
                image_url nvarchar(200) NOT NULL,
                updated_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.daftjunk_room') IS NULL
            CREATE TABLE dbo.daftjunk_room (
                map_name nvarchar(40) NOT NULL,
                x int NOT NULL,
                y int NOT NULL,
                kind nvarchar(20) NOT NULL,
                name nvarchar(200) NULL,
                shop_id int NULL,
                PRIMARY KEY (map_name, x, y)
            );
            """
        )
        con.commit()
        cur.execute(
            """
            IF COL_LENGTH('dbo.place', 'is_street') IS NULL
                ALTER TABLE dbo.place ADD is_street bit NOT NULL
                    CONSTRAINT DF_place_is_street DEFAULT 0;
            IF COL_LENGTH('dbo.room_map', 'is_street') IS NULL
                ALTER TABLE dbo.room_map ADD is_street bit NOT NULL
                    CONSTRAINT DF_room_map_is_street DEFAULT 0;
            IF OBJECT_ID('dbo.shop_list') IS NULL
            CREATE TABLE dbo.shop_list (
                shop_list_id int IDENTITY PRIMARY KEY,
                city nvarchar(40) NOT NULL,
                room_id nvarchar(64) NOT NULL,
                shop_name nvarchar(200) NOT NULL,
                shop_kind nvarchar(20) NOT NULL,
                source nvarchar(20) NOT NULL,
                list_text nvarchar(max) NULL,
                listed_at datetime2 NOT NULL DEFAULT sysdatetime()
            );
            IF OBJECT_ID('dbo.shop_list_item') IS NULL
            CREATE TABLE dbo.shop_list_item (
                shop_list_id int NOT NULL REFERENCES dbo.shop_list(shop_list_id),
                item_name nvarchar(400) NOT NULL,
                item_count int NULL,
                price_text nvarchar(80) NULL
            );
            """
        )
        con.commit()


def location_id(cur, name: str, notes: str = "") -> int:
    cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", name)
    row = cur.fetchone()
    if row:
        cur.execute(
            "UPDATE dbo.location SET notes = ?, updated_at = sysdatetime() WHERE location_id = ?",
            notes or None,
            row[0],
        )
        return row[0]
    cur.execute("INSERT INTO dbo.location (name, notes) OUTPUT INSERTED.location_id VALUES (?, ?)", name, notes or None)
    return cur.fetchone()[0]


def save_place(name: str, exits: dict, items: list[tuple[str, str]], notes: str = "") -> None:
    """exits: direction -> destination name or '' if the far room is not known yet."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        here = location_id(cur, name, notes)
        for direction, dest in exits.items():
            cur.execute(
                """
                MERGE dbo.location_exit AS t
                USING (SELECT ? AS from_location_id, ? AS direction) AS s
                ON t.from_location_id = s.from_location_id AND t.direction = s.direction
                WHEN MATCHED THEN UPDATE SET to_name = COALESCE(?, t.to_name), confirmed = 1
                WHEN NOT MATCHED THEN INSERT (from_location_id, direction, to_name)
                    VALUES (?, ?, ?);
                """,
                here,
                direction,
                dest or None,
                here,
                direction,
                dest or None,
            )
        for item_name, kind in items:
            cur.execute(
                """
                IF NOT EXISTS (
                    SELECT 1 FROM dbo.location_item
                    WHERE location_id = ? AND item_name = ? AND kind = ?
                )
                INSERT INTO dbo.location_item (location_id, item_name, kind) VALUES (?, ?, ?)
                """,
                here,
                item_name,
                kind,
                here,
                item_name,
                kind,
            )
        con.commit()


def save_shop_refuse(items: list[str], shop_kind: str = "general store", notes: str = "") -> None:
    """Replace the refused-item list for one shop kind."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute("DELETE FROM dbo.shop_refuse WHERE shop_kind = ?", shop_kind)
        for item_name in items:
            cur.execute(
                "INSERT INTO dbo.shop_refuse (item_name, shop_kind, notes) VALUES (?, ?, ?)",
                item_name,
                shop_kind,
                notes or None,
            )
        con.commit()


def add_shop_refuse(item_name: str, shop_kind: str = "general store", notes: str = "") -> None:
    """Keep one refused item name. Existing rows stay."""
    name = " ".join((item_name or "").lower().split())
    if not name:
        return
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT 1 FROM dbo.shop_refuse WHERE item_name = ?", name)
        if cur.fetchone():
            return
        cur.execute(
            "INSERT INTO dbo.shop_refuse (item_name, shop_kind, notes) VALUES (?, ?, ?)",
            name,
            shop_kind,
            notes or None,
        )
        con.commit()


def save_sale_price(item_name: str, item_count: int, total_pence: int | None, price_text: str) -> None:
    """Keep one loot-sale price. Each sale is a new row."""
    name = " ".join((item_name or "").lower().split())
    text = " ".join((price_text or "").split())
    if not name or not text:
        return
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            INSERT INTO dbo.sale_price (item_name, item_count, total_pence, price_text)
            VALUES (?, ?, ?, ?)
            """,
            name,
            int(item_count),
            total_pence,
            text[:300],
        )
        con.commit()


def save_shop_list(
    city: str,
    room_id: str,
    shop_name: str,
    shop_kind: str,
    source: str,
    items: list[tuple[str, int | None, str]],
    list_text: str = "",
) -> int:
    """Replace a catalog snapshot, or append a live shop list, for later search."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        if source == "quow":
            cur.execute(
                """
                SELECT shop_list_id FROM dbo.shop_list
                WHERE room_id = ? AND source = 'quow'
                """,
                room_id,
            )
            old = [row[0] for row in cur.fetchall()]
            for shop_list_id in old:
                cur.execute("DELETE FROM dbo.shop_list_item WHERE shop_list_id = ?", shop_list_id)
                cur.execute("DELETE FROM dbo.shop_list WHERE shop_list_id = ?", shop_list_id)
        cur.execute(
            """
            INSERT INTO dbo.shop_list (city, room_id, shop_name, shop_kind, source, list_text)
            OUTPUT INSERTED.shop_list_id
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            city[:40],
            room_id[:64],
            shop_name[:200],
            shop_kind[:20],
            source[:20],
            list_text or None,
        )
        shop_list_id = int(cur.fetchone()[0])
        for item_name, item_count, price_text in items:
            name = (item_name or "").strip()
            if not name:
                continue
            cur.execute(
                """
                INSERT INTO dbo.shop_list_item (shop_list_id, item_name, item_count, price_text)
                VALUES (?, ?, ?, ?)
                """,
                shop_list_id,
                name[:400],
                item_count,
                (price_text or "")[:80] or None,
            )
        con.commit()
        return shop_list_id


def search_shop_lists(needle: str, city: str = "") -> list[dict]:
    """Latest saved shop-list rows whose item name contains needle."""
    ensure()
    text = (needle or "").strip()
    if not text:
        return []
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT l.city, l.room_id, l.shop_name, l.shop_kind, l.source, l.listed_at,
                   i.item_name, i.item_count, i.price_text
            FROM dbo.shop_list_item i
            JOIN dbo.shop_list l ON l.shop_list_id = i.shop_list_id
            WHERE i.item_name LIKE ?
              AND (? = '' OR l.city = ?)
            ORDER BY l.listed_at DESC, l.shop_name, i.item_name
            """,
            "%" + text + "%",
            city or "",
            city or "",
        )
        found = []
        for row in cur.fetchall():
            found.append(
                {
                    "city": row[0],
                    "room_id": row[1],
                    "shop_name": row[2],
                    "shop_kind": row[3],
                    "source": row[4],
                    "listed_at": str(row[5]),
                    "item_name": row[6],
                    "item_count": row[7],
                    "price_text": row[8] or "",
                }
            )
        return found


def latest_shop_items(room_id: str) -> list[str]:
    """Item names from the newest saved list for one shop."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT TOP 1 shop_list_id
            FROM dbo.shop_list
            WHERE room_id = ? AND source = 'live'
            ORDER BY listed_at DESC
            """,
            room_id,
        )
        row = cur.fetchone()
        if not row:
            return []
        cur.execute(
            "SELECT item_name FROM dbo.shop_list_item WHERE shop_list_id = ?",
            row[0],
        )
        return [item[0] for item in cur.fetchall()]


def load_shop_refuse(shop_kind: str = "general store") -> list[str]:
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT item_name FROM dbo.shop_refuse WHERE shop_kind = ? ORDER BY item_name",
            shop_kind,
        )
        return [row[0] for row in cur.fetchall()]


def load_route(name: str) -> list[tuple[str, str]]:
    """Saved steps for a route, or an empty list when the route is new."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            name,
        )
        return [(row[0], row[1] or "") for row in cur.fetchall()]


def route_meta(name: str) -> tuple[str, str]:
    """Existing purpose and hunt notes, or blanks for a new hunt."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT purpose FROM dbo.route WHERE name = ?", name)
        route = cur.fetchone()
        cur.execute("SELECT notes FROM dbo.hunt WHERE name = ?", name)
        hunt = cur.fetchone()
        purpose = (route[0] or "") if route else ""
        notes = (hunt[0] or "") if hunt else ""
        return purpose, notes


def save_route(name: str, steps: list[tuple[str, str]], purpose: str, hunt: str, hunt_notes: str) -> None:
    """steps: (direction, note). Replaces that route's steps and links the hunt."""
    ensure()
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT route_id FROM dbo.route WHERE name = ?", name)
        row = cur.fetchone()
        if row:
            route_id = row[0]
            cur.execute("UPDATE dbo.route SET purpose = ? WHERE route_id = ?", purpose, route_id)
            cur.execute("DELETE FROM dbo.route_step WHERE route_id = ?", route_id)
        else:
            cur.execute("INSERT INTO dbo.route (name, purpose) OUTPUT INSERTED.route_id VALUES (?, ?)", name, purpose)
            route_id = cur.fetchone()[0]
        for number, (direction, note) in enumerate(steps, start=1):
            cur.execute(
                "INSERT INTO dbo.route_step (route_id, step_no, direction, note) VALUES (?, ?, ?, ?)",
                route_id,
                number,
                direction,
                note,
            )
        cur.execute("SELECT hunt_id FROM dbo.hunt WHERE name = ?", hunt)
        if cur.fetchone():
            cur.execute("UPDATE dbo.hunt SET route_id = ?, notes = ? WHERE name = ?", route_id, hunt_notes, hunt)
        else:
            cur.execute(
                "INSERT INTO dbo.hunt (name, route_id, notes) VALUES (?, ?, ?)",
                hunt,
                route_id,
                hunt_notes,
            )
        con.commit()


def seed_walked() -> None:
    """Rooms and the survey steps confirmed this session."""
    save_place(
        "Filigree Street at the Assassins' wall",
        {"northeast": "Filigree Street enters Peasant Parade", "west": "Queen Shelox corner"},
        [],
        "Exits confirmed: northeast, west.",
    )
    save_place(
        "Filigree Street enters Peasant Parade",
        {
            "southwest": "Filigree Street at the Assassins' wall",
            "east": "Northwest corner of Peasant Parade",
            "south": "",
        },
        [],
        "South is the Assassins' front, not the way to Turnwise.",
    )
    save_place(
        "Northwest corner of Peasant Parade",
        {"west": "Filigree Street enters Peasant Parade", "east": "Peasant Parade at the pillory", "northeast": "", "south": ""},
        [],
        "West returns to Filigree. East continues the parade.",
    )
    save_place(
        "Peasant Parade at the pillory",
        {
            "west": "Northwest corner of Peasant Parade",
            "north": "Lower Broadway enters Peasant Parade",
            "southwest": "",
            "northeast": "palace gate",
        },
        [("chicken body feather", "floor"), ("pillory", "fixture")],
        "Northeast is the palace gate. Do not take it. Feathers stay on the ground.",
    )
    save_place(
        "Lower Broadway enters Peasant Parade",
        {"south": "Peasant Parade at the pillory", "northwest": "Brass Bridge", "northeast": "", "east": "", "southwest": ""},
        [],
        "Northwest is the Brass Bridge. Survey halted here. East and south follow the palace wall.",
    )
    save_route(
        "turnwise-plaza-survey",
        [
            ("northeast", "Assassins' wall onto the parade"),
            ("east", "Filigree enters Peasant Parade"),
            ("east", "northwest corner of the parade"),
            ("north", "pillory, away from the palace gate"),
        ],
        "First circuit toward Turnwise Broadway, Plaza of Broken Moons, Sator Square, and the lumpy bit.",
        "street survey",
        "Halted at Lower Broadway enters Peasant Parade. Exits northeast, east, south, southwest, northwest. Next step not chosen. Sailor at the pillory was equal and was not fought.",
    )


if __name__ == "__main__":
    try:
        seed_walked()
    except Exception as exc:
        __import__("pathlib").Path(r"D:\mud\disc-db-seed.txt").write_text(repr(exc), encoding="utf-8")
        raise
    with connect() as con:
        cur = con.cursor()
        lines = []
        for table in ("location", "location_exit", "location_item", "route", "route_step", "hunt"):
            cur.execute(f"SELECT COUNT(*) FROM dbo.{table}")
            lines.append(f"{table} {cur.fetchone()[0]}")
        (h_path := __import__("pathlib").Path(r"D:\mud\disc-db-seed.txt")).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
