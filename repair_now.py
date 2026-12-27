"""Kept-item repair from the Trainer.

No argument runs the Repair tab ticks. One argument runs that type:
weapons, armor, leather, or cloth.
"""
import sys

import hatchett_train
import reset

if not hatchett_train.at_hatchett():
    print("FAULT not at the Trainer")
    raise SystemExit(2)
only = sys.argv[1] if len(sys.argv) > 1 else None
print("REPAIR start", only or "selected")
reset.maintain(only)
print("DONE repair")
