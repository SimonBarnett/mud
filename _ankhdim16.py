import disc_db

steps = disc_db.load_route("Ankh")
print("around first street notes before moon")
for i in range(348, 365):
    direction, note = steps[i - 1]
    print(f"{i:3} {direction:10} {' '.join((note or '').split())[:90]}")
print("--- last 8 ---")
for i in range(len(steps) - 7, len(steps) + 1):
    direction, note = steps[i - 1]
    print(f"{i:3} {direction:10} {' '.join((note or '').split())[:90]}")
print("--- notes that are not moon, after 356 ---")
for i, (direction, note) in enumerate(steps, start=1):
    if i > 356 and "waning gibbous moon" not in (note or ""):
        print(f"{i:3} {direction:10} {' '.join((note or '').split())[:100]}")
