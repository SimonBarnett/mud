"""Store every Quow map, room, and exit in the disc database."""
import sqlite3

import disc_db
import quow_map

quow_map.load()
src = sqlite3.connect(quow_map.DB_PATH)
cur = src.cursor()
cur.execute("SELECT room_id, map_id, xpos, ypos, room_short, room_type FROM rooms")
rooms = cur.fetchall()
cur.execute("SELECT room_id, connect_id, exit, guessed FROM room_exits")
exits = cur.fetchall()
src.close()

disc_db.ensure()
with disc_db.connect() as con:
    db = con.cursor()
    db.execute(
        """
        IF OBJECT_ID('dbo.quow_map') IS NULL
        CREATE TABLE dbo.quow_map (
            map_id int NOT NULL PRIMARY KEY,
            name nvarchar(80) NOT NULL,
            image_file nvarchar(80) NOT NULL
        );
        IF OBJECT_ID('dbo.quow_room') IS NULL
        CREATE TABLE dbo.quow_room (
            room_id nvarchar(40) NOT NULL PRIMARY KEY,
            map_id int NOT NULL,
            x int NOT NULL,
            y int NOT NULL,
            room_short nvarchar(300) NOT NULL,
            room_type nvarchar(40) NULL
        );
        IF OBJECT_ID('dbo.quow_exit') IS NULL
        CREATE TABLE dbo.quow_exit (
            room_id nvarchar(40) NOT NULL,
            connect_id nvarchar(40) NOT NULL,
            exit_name nvarchar(80) NOT NULL,
            guessed int NOT NULL,
            PRIMARY KEY (room_id, exit_name, connect_id)
        );
        """
    )
    db.execute("DELETE FROM dbo.quow_exit")
    db.execute("DELETE FROM dbo.quow_room")
    db.execute("DELETE FROM dbo.quow_map")
    db.executemany(
        "INSERT INTO dbo.quow_map (map_id, name, image_file) VALUES (?, ?, ?)",
        [(map_id, name, image) for map_id, (name, image) in quow_map.MAPS.items()],
    )
    db.executemany(
        """
        INSERT INTO dbo.quow_room (room_id, map_id, x, y, room_short, room_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rooms,
    )
    db.executemany(
        """
        INSERT INTO dbo.quow_exit (room_id, connect_id, exit_name, guessed)
        VALUES (?, ?, ?, ?)
        """,
        exits,
    )
    con.commit()
    db.execute("SELECT COUNT(*) FROM dbo.quow_map")
    maps = db.fetchone()[0]
    db.execute("SELECT COUNT(*) FROM dbo.quow_room")
    stored_rooms = db.fetchone()[0]
    db.execute("SELECT COUNT(*) FROM dbo.quow_exit")
    stored_exits = db.fetchone()[0]
    db.execute("SELECT COUNT(*) FROM dbo.quow_room WHERE x IS NULL OR y IS NULL")
    missing = db.fetchone()[0]
    db.execute("SELECT COUNT(DISTINCT map_id) FROM dbo.quow_room")
    maps_with_rooms = db.fetchone()[0]

print(
    f"maps {maps} rooms {stored_rooms}/{len(rooms)} exits {stored_exits}/{len(exits)} "
    f"missing_xy {missing} maps_with_rooms {maps_with_rooms}"
)
if maps != len(quow_map.MAPS) or stored_rooms != len(rooms) or stored_exits != len(exits) or missing:
    raise SystemExit(1)
print("DONE")
