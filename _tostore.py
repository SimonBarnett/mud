"""Hunt to the nearest recorded general store and sell loot."""
import os

import _qfil as hunt

hunt.RUNLOG.write_text("", encoding="utf-8")
hunt.PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
print = hunt.print

print("STORE TRIP")
hunt.record_location(hunt.plain())
burden = hunt.burden_now()
if burden is None or burden <= 40:
    print(f"FAULT burden is {burden}, not over 40")
    raise SystemExit(2)
if not hunt.sell_at_store():
    raise SystemExit(2)
print("DONE")
