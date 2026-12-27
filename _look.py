import hunt_loop as h
h.send("look")
text = h.console()
at = text.rfind(">> 'look'")
print(h.plain(text[at:])[-1500:])
