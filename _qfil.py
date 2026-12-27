"""Put every trinket in the satchel during loot. Trinkets already includes gold things."""
import hunt_loop as h

ALIAS = (
    "alias loot get all except trashloot&trashloot2&trashloot3&trashloot4"
    "&pennies&ankh-morpork pence from every corpse;"
    "drop pennies;put trinkets in satchel;"
    "pib unkept all except worn things&coins&trinkets;sta coins"
)

print(h.plain(h.send(ALIAS, timeout=20)))
print("---")
print(h.plain(h.send("alias loot", timeout=20)))
print("DONE", flush=True)
