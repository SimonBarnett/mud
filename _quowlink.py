"""Store the live Barbican vault exits that Quow omitted."""
import disc_db
import quow_map

quow_map.load()
rows = []
for map_id, src_short, x, y, exit_name, dest_short in quow_map.LIVE_LINKS:
    src = quow_map._room_at(map_id, src_short, x, y)
    dest = quow_map._room_at(map_id, dest_short, x, y)
    print(src_short, src, exit_name, dest_short, dest)
    if src and dest:
        rows.append((src, dest, exit_name, 0))

with disc_db.connect() as con:
    cur = con.cursor()
    for src, dest, exit_name, guessed in rows:
        cur.execute(
            """
            IF NOT EXISTS (
                SELECT 1 FROM dbo.quow_exit
                WHERE room_id = ? AND exit_name = ? AND connect_id = ?
            )
            INSERT INTO dbo.quow_exit (room_id, connect_id, exit_name, guessed)
            VALUES (?, ?, ?, ?)
            """,
            src,
            exit_name,
            dest,
            src,
            dest,
            exit_name,
            guessed,
        )
    con.commit()
    cur.execute("SELECT COUNT(*) FROM dbo.quow_exit")
    print("quow_exit", cur.fetchone()[0])
