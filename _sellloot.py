import hunt_loop as h


def sell_now() -> None:
    sold = h.send("sell staff")
    print(h.plain(sold))
    low = sold.lower()
    if any(word in low for word in h.FULL):
        h.status("shop full, still carrying the staff")
    elif any(word in low for word in h.REFUSAL) or "what?" in low or "don't want" in low or "not interested" in low:
        dropped = h.send("drop staff")
        print(h.plain(dropped))
        h.send("bury staff")


if h.loot_blocked():
    raise SystemExit(2)
h.with_club_away(sell_now)
