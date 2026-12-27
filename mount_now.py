"""Horse care from the Trainer."""
import hatchett_train
import reset

if not hatchett_train.at_hatchett():
    print("FAULT not at the Trainer")
    raise SystemExit(2)
print("MOUNT start")
reset.care_mount()
print("DONE mount")
