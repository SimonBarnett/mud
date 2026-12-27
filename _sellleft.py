"""Sell the loot left in the backpack after the aborted sale."""
import hunt_loop as h

for label in ("ruffled shirt", "silk underwear", "black dress shoes"):
    reply = h.plain(h.send(f"sellbp {label}", timeout=30))
    print("SELL", label)
    print(" ".join(reply.split())[-300:])
    if "you sell" not in reply.lower():
        alt = h.plain(h.send(f"sell {label}", timeout=25))
        print("RETRY", " ".join(alt.split())[-240:])

listing = h.plain(h.send("l bp", timeout=25))
print("BP", " ".join(listing.split())[-400:])
