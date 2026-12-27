"""Drop location rows whose names are map glyphs. Run as the machine account."""
import pyodbc

con = pyodbc.connect(
    "DRIVER={SQL Server};SERVER=walrus,14333;DATABASE=disc;Trusted_Connection=yes;",
    autocommit=True,
)
cur = con.cursor()
cur.execute(
    """
    DELETE FROM dbo.location_exit
    WHERE from_location_id IN (
        SELECT location_id FROM dbo.location
        WHERE name NOT LIKE '%[A-Za-z]%' OR name LIKE '%*%' OR name LIKE '%/%'
           OR name LIKE '%|%' OR name LIKE '%$%'
    )
    OR to_name NOT LIKE '%[A-Za-z]%'
    """
)
print("exits", cur.rowcount)
cur.execute(
    """
    DELETE FROM dbo.location_item
    WHERE location_id IN (
        SELECT location_id FROM dbo.location
        WHERE name NOT LIKE '%[A-Za-z]%' OR name LIKE '%*%' OR name LIKE '%/%'
           OR name LIKE '%|%' OR name LIKE '%$%'
    )
    """
)
print("items", cur.rowcount)
cur.execute("DELETE FROM dbo.location WHERE name NOT LIKE '%[A-Za-z]%' OR name LIKE '%*%' OR name LIKE '%/%' OR name LIKE '%|%' OR name LIKE '%$%'")
print("locations", cur.rowcount)
