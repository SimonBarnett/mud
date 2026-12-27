"""List saved general-store refuse names. Sends no game command."""
import disc_db

names = disc_db.load_shop_refuse()
print("count", len(names))
for name in names:
    print(name)
print("--- licence/wellie ---")
for name in names:
    low = name.lower()
    if "licen" in low or "wellie" in low or "licence" in low:
        print("hit", name)
