"""Print saved routes that lead toward the vault or Hatchett."""
import disc_db

for name in (
    "palace-ne-to-plaza",
    "to-vault",
    "hq-to-sator",
    "filigree-store-to-hatchett",
):
    steps = disc_db.load_route(name)
    print(name, len(steps))
    for i, (direction, note) in enumerate(steps, 1):
        note = " ".join((note or "").split())
        print(f"  {i} {direction} {note[:100]}")
