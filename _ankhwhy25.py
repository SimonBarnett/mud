import disc_db
steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[298:312], start=299):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:120]}")
