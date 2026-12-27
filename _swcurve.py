"""Take southwest when that is the printed Endless Street curve."""
import _wayhunt as w

w.h.send("look")
found = w.h.exits_of(w.room())
print(f"exits {found}", flush=True)
if "southwest" not in found:
    print("FAULT southwest not an exit")
    raise SystemExit(0)
chunk = w.h.send("southwest")
if w.blocked(chunk):
    print("FAULT blocked southwest")
    raise SystemExit(0)
steps = w.load()
steps.append(("southwest", w.room_note()))
w.save(steps)
print(f"{len(steps)} southwest ok", flush=True)
print("MOVED", flush=True)
