"""Mount care and kept-item repair from the Trainer."""
import hatchett_train
import reset

if not hatchett_train.at_hatchett():
    print("FAULT not at the Trainer")
    raise SystemExit(2)
print("MOUNT REPAIR start")
if reset.reset_step("mount"):
    reset.care_mount()
else:
    print("SKIP mount")
reset.maintain()
print("DONE mount repair")
