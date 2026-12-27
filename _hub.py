import disc_db
disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.name, e.direction, e.to_name
        FROM dbo.location_exit e
        JOIN dbo.location l ON l.location_id = e.from_location_id
        WHERE e.to_name LIKE '%ubward%' OR l.name LIKE '%ubward%'
           OR e.to_name LIKE '%abbage%' OR l.name LIKE '%abbage%'
           OR e.to_name LIKE '%New Bridge%' OR l.name LIKE '%New Bridge%'
           OR e.to_name LIKE '%Contract%' OR l.name LIKE '%Contract%'
           OR e.to_name LIKE '%Mincing%' OR l.name LIKE '%Mincing%'
           OR e.to_name LIKE '%Onion%' OR l.name LIKE '%Onion%'
           OR e.to_name LIKE '%second hand%' OR l.name LIKE '%second hand%'
           OR e.to_name LIKE '%Zephire%' OR l.name LIKE '%Zephire%'
        """
    )
    for src, direction, dest in cur.fetchall():
        print(direction, "|", " ".join(src.split())[:70], "->", " ".join((dest or "").split())[:70])
