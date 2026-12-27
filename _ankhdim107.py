import daftjunk_minimap as m
import hunt_loop as h

block = m.room_block(h.console())
low = " ".join(block.lower().split())
print(low)
print("---")
print("commercial", "commercial buildings" in low)
print("phedre", "phedre road" in low)
print("clacks", "miniature clacks" in low)
print("phrase", "predominately given over to commercial buildings" in low)
