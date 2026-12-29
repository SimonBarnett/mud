"""Set the cry alias from the Targets tab. Does not change clubiai."""
import hunt_loop as h

h.apply_warcry()
print("DONE cry", h.warcry_text(), flush=True)
