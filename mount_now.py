"""Horse care wherever dobin is standing."""
import reset
import ritual_stall

ritual_stall.begin("mount")
print("MOUNT start")
reset.care_mount()
print("DONE mount")
ritual_stall.finish("DONE mount")
