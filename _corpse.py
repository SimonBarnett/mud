import hunt_loop as h

print("GET", flush=True)
if h.loot_blocked():
    print("STILL FIGHTING", flush=True)
    raise SystemExit(2)


def work() -> None:
    print(h.plain(h.send("get all from corpse", timeout=25))[-2000:], flush=True)
    print("INV", flush=True)
    print(h.plain(h.send("inv", timeout=20))[-2000:], flush=True)


h.with_club_away(work)
print("DONE", flush=True)
