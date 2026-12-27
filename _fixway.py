"""Drop the Zephire shop-exit step that is not an exit from the street."""
import disc_db

ROUTE = "hq-waypoint-circuit"

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT purpose FROM dbo.route WHERE name = ?", ROUTE)
    purpose = cur.fetchone()[0]
    cur.execute(
        """
        SELECT h.name, h.notes
        FROM dbo.hunt h
        JOIN dbo.route r ON r.route_id = h.route_id
        WHERE r.name = ?
        """,
        ROUTE,
    )
    hunt = cur.fetchone()
    cur.execute(
        """
        SELECT s.direction, s.note
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = ?
        ORDER BY s.step_no
        """,
        ROUTE,
    )
    steps = [(row[0], row[1] or "") for row in cur.fetchall()]

if len(steps) != 781:
    raise SystemExit(f"unexpected length {len(steps)}")
got = [steps[i][0] for i in range(316, 322)]
if got != ["northwest", "north", "southeast", "southeast", "south", "southeast"]:
    raise SystemExit(f"unexpected steps 317-322 {got}")

# Step 318 north leaves Mrs Green's shop. The walk is already on the shop street.
steps = steps[:317] + steps[318:]

hunt_name = hunt[0] if hunt else "waypoint street circuit"
hunt_notes = hunt[1] if hunt else ""
disc_db.save_route(ROUTE, steps, purpose, hunt_name, hunt_notes)
print(f"SAVED {len(steps)}")
print("317-322", [steps[i][0] for i in range(316, 322)])
print("LAST", [steps[-2][0], steps[-1][0]])
