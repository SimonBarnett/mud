import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT l.name, e.direction, e.to_name
    FROM dbo.location l
    JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.name LIKE '%hopper%'
       OR l.name LIKE '%euphrasy%'
       OR l.name LIKE '%esoteric%'
       OR l.name LIKE '%lobbin%'
       OR l.name LIKE '%dolly%'
       OR l.name LIKE '%zeph%'
    ORDER BY l.name, e.direction
    """
)
current = None
for name, direction, dest in cur.fetchall():
    if name != current:
        print()
        print(name[:150])
        current = name
    print(f"  {direction}: {(dest or '')[:110]}")
