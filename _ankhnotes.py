import disc_db
steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[196:215], start=197):
    print(f"{i:3} {d:8} {' '.join((note or '').split())}")
