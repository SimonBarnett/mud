"""Continue reset after the vault walk was interrupted on Turnwise Broadway."""
import hatchett_train
import hunt_loop as h
import reset

REMAINING = (
    "northeast",
    "north",
    "northeast",
    "down",
    "north",
)

reset.reply_text("look", timeout=20)
room = reset.room_text().lower()
if "iron-lined" not in room:
    if "upper broadway fork" not in room and "turnwise broadway" not in room:
        print("FAULT unexpected room before vault resume")
        print(" ".join(reset.room_text().split())[:240])
        raise SystemExit(2)
    reset.walk_route(REMAINING, "VAULT")
    reset.reply_text("look", timeout=20)
    if "iron-lined" not in reset.room_text().lower():
        print("FAULT vault route missed the iron-lined room")
        raise SystemExit(2)
    print("VAULT arrived")

reset.store_gold()
reset.store_forex()
reset.reply_text("look in drawer", timeout=25)
reset.to_hatchett()
if not hatchett_train.at_hatchett():
    print("FAULT vault trip did not return to Hatchett")
    raise SystemExit(2)
reset.unburden()
h.refresh_hover_panels()
print("DONE reset")
