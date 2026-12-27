import cmd1
moves = ["east", "southeast", "east", "east", "east", "east", "east", "east", "look"]
for m in moves:
    t = cmd1.one(m, 14, 1.8)
    print(m, " ".join(t.split())[-180:])
