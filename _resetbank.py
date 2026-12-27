"""Finish the purse deposit after the bank arrival check raced a look command."""
import hatchett_train
import hunt_loop as h
import reset

reset.reply_text("look", timeout=20)
if not reset.in_bank():
    print("FAULT not in Bing's Bank")
    raise SystemExit(2)

print("BANK deposit purse shrapnel")
reset.deposit_shrapnel()
reset.walk_dirs(("southwest", "northwest", "northwest", "southwest"))
reset.reply_text("look", timeout=20)
if not hatchett_train.at_hatchett():
    print("FAULT shrapnel deposit did not return to Hatchett")
    raise SystemExit(2)

listing = reset.backpack_listing()
print("BP", " ".join(listing.split())[-180:])
if not reset.backpack_empty(listing):
    print("FAULT backpack not empty")
    raise SystemExit(2)

h.refresh_hover_panels()
print("DONE reset")
