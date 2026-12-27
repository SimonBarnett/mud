"""Show Ankh-Morpork steps around the Sator north fault. No commands."""
import disc_db

combined = disc_db.load_route("Ankh-Morpork")
morpork = disc_db.load_route("Morpork")
print("combined", len(combined), "morpork", len(morpork))
print("meta combined", disc_db.route_meta("Ankh-Morpork"))
print("meta morpork", disc_db.route_meta("Morpork"))
# Morpork step 30 is combined index? find first mismatch of suffix
for i, step in enumerate(morpork):
    # search
    pass
# print combined steps that look like the Sator stretch
for n in range(660, 690):
    d, note = combined[n - 1]
    print(f"C{n} {d} | {note[:80]}")
print("--- morpork 28-44 ---")
for n in range(28, 45):
    d, note = morpork[n - 1]
    print(f"M{n} {d}")
print("combined step 663", combined[662] if len(combined) > 662 else None)
