"""Replace Morpork step 30 north with northwest. Sends no commands."""
import disc_db

steps = disc_db.load_route("Morpork")
purpose, notes = disc_db.route_meta("Morpork")
print("BEFORE", steps[29])
direction, note = steps[29]
if direction != "north":
    raise SystemExit(f"unexpected step 30 {direction}")
steps[29] = ("northwest", note)
disc_db.save_route("Morpork", steps, purpose, "Morpork", notes)
again = disc_db.load_route("Morpork")
print("AFTER", again[29], "NEXT", again[30], "COUNT", len(again))
