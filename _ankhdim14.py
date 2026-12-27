import disc_db

steps = disc_db.load_route("Ankh")
# Find where street notes give way to the repeated moon note.
moon = 0
for i, (direction, note) in enumerate(steps, start=1):
    if "waning gibbous moon" in (note or ""):
        moon += 1
        if moon <= 3 or i > len(steps) - 3:
            print(i, direction, " ".join((note or "").split())[:80])
print("moon notes", moon)
print("first moon step", next(i for i, (_d, n) in enumerate(steps, start=1) if "waning gibbous moon" in (n or "")))
