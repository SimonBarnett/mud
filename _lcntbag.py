"""Make lcnt check dobin's saddlebags, then confirm the alias and one look."""
import hunt_loop as h

define = "alias lcnt open containers;inv;look containers;check dobin saddlebags;close containers"
print(h.plain(h.send(define, timeout=20)))
print("---ALIAS---")
print(h.plain(h.send("alias lcnt", timeout=20)))
print("---LCNT---")
print(h.plain(h.send("lcnt", timeout=40)))
print("DONE", flush=True)
