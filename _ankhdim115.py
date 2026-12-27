import disc_db

steps = disc_db.load_route("Ankh")
print("tail")
for i in range(620, len(steps)):
    note = " ".join(steps[i][1].split())
    print(f"{i+1:3} {steps[i][0]:10} {note[:110]}")

print("--- db phedre ---")
con = disc_db.connect()
cur = con.cursor()
# discover tables
cur.execute("SELECT name FROM sys.tables ORDER BY name")
print("tables", [r[0] for r in cur.fetchall()])
