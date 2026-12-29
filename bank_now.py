"""Bank deposit in the current bank. This ritual does not walk.

Reset walks from the Trainer to the bank and back.
"""
import reset
import ritual_stall

ritual_stall.begin("bank")
print("BANK start")
reset.unburden(force=True, walk=False)
ritual_stall.finish("DONE bank")
