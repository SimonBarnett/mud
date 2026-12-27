import hunt_loop as h
from _nw import sentence

text = h.plain(h.send("say Straight to the afterlife.", timeout=25))
print(text[-1500:], flush=True)
print("---", flush=True)
room = h.plain(h.send("look", timeout=20))
print(room[-1200:], flush=True)
print("DONE", flush=True)
