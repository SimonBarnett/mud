"""Deposit remaining purse shrapnel, then return to Hatchett."""
import hatchett_train
import hunt_loop as h
import reset

if not hatchett_train.at_hatchett():
    reset.reply_text("look", timeout=20)
if not hatchett_train.at_hatchett():
    print("FAULT not at Robert Hatchett")
    raise SystemExit(2)

reset.walk_dirs(("northeast", "southeast", "southeast", "northeast"))
reset.reply_text("look", timeout=20)
if not reset.in_bank():
    print("FAULT not in Bing's Bank")
    raise SystemExit(2)

print("BANK remaining shrapnel")
reset.deposit_shrapnel()
reset.walk_dirs(("southwest", "northwest", "northwest", "southwest"))
reset.reply_text("look", timeout=20)
if not hatchett_train.at_hatchett():
    print("FAULT shrapnel deposit did not return to Hatchett")
    raise SystemExit(2)

h.refresh_hover_panels()
print("DONE reset")
