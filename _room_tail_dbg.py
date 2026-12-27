"""See why room_block misses Jonas's office. No commands."""
import hunt_loop as h
import daftjunk_minimap as d

text = h.console()
print("console", len(text))
tail = d._room_tail(text)
print("tail", len(tail))
plain = h.plain(tail)
print("obvious", plain.lower().rfind("obvious exit"))
print("tail end:")
print(plain[-600:])
print("full last obvious", h.plain(text).lower().rfind("obvious exit"))
print("block", repr(d.room_block(text)[:200]))
