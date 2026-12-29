"""Kept-item repair in the current room.

No argument runs the Repair tab ticks. One argument runs that type:
weapons, armor, leather, or cloth. This ritual does not walk.
Reset walks from the Trainer to the smithy and back.
"""
import sys

import reset
import ritual_stall

ritual_stall.begin("repair")
only = sys.argv[1] if len(sys.argv) > 1 else None
print("REPAIR start", only or "selected")
reset.maintain(only, walk=False)
print("DONE repair")
ritual_stall.finish("DONE repair")
