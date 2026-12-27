import disc_db
con = disc_db.connect()
cur = con.cursor()
cur.execute("""
SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA='dbo'
ORDER BY TABLE_NAME, ORDINAL_POSITION
""")
for row in cur.fetchall():
    print(f"{row[0]}.{row[1]} {row[2]}")
con.close()
