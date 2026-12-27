"""Show the room where the Morpork hunt faulted and the saved step."""
from pathlib import Path

import disc_db
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-4000:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 420) : at + 120].split()) if at >= 0 else "no-exit")
print("TAIL", " ".join(plain[-350:].split()))
print("LOG")
print("\n".join(Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT s.step_no, s.direction
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = ? AND s.step_no BETWEEN 414 AND 424
        ORDER BY s.step_no
        """,
        "Morpork",
    )
    for step_no, direction in cur.fetchall():
        print("STEP", step_no, direction)
