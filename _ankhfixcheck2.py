import hunt_loop as h
import daftjunk_minimap as m

block = m.room_block(h.console())
low = " ".join(block.lower().split())
print("quaint", "quaint store on filigree street" in low)
print("counter", "long wooden counter" in low)
print("under", m.underdock_room(block) if hasattr(m, "underdock_room") else "no")
print(low[:400])
# call landmark and also show source line
import inspect
print("file", inspect.getsourcefile(m.landmark))
src = inspect.getsource(m.landmark)
print("has store landmark", "Filigree Street quaint store" in src)
