import disc_db

steps = [d for d, _n in disc_db.load_route("Ankh")]
print("saved from 357")
print(" ".join(steps[356:356+40]))
print("count", len(steps))
