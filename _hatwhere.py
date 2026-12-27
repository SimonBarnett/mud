import hunt_loop as h
import hatchett_train as t

print("ROOM_HERE:")
print(t.room_here()[:500])
text = h.plain(h.console())
at = text.lower().rfind("obvious exit")
print("LAST ROOM:")
print(text[max(0, at - 400): at + 180])
