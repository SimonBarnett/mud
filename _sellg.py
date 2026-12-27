import hunt_loop as h


def sell_now() -> None:
    text = h.send("sell gloves", timeout=20)
    print(text[-1200:], flush=True)


if h.loot_blocked():
    raise SystemExit(2)
h.with_club_away(sell_now)
print("DONE", flush=True)
