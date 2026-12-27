import hunt_loop as h

print(h.send("advance adventuring.perception to 25", timeout=25)[-700:])
print(h.send("advance adventuring.direction to 25", timeout=25)[-700:])
print(h.send("skills adventuring.perception", timeout=20)[-400:])
print(h.send("skills adventuring.direction", timeout=20)[-400:])
print(h.send("score", timeout=20)[-280:])
print(h.send("inv", timeout=20)[-180:])
