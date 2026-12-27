import hunt_loop as h

room = """
There are two obvious exits: north and southwest.
A pious priest, an angry yellow zombie and a holy man are standing here.
A street lamp is here.
"""
print("beings", h.beings(room))
print("man", h.priest_target("man", room))
print("zombie", h.priest_target("zombie", room))
print("priest", h.priest_target("priest", room))

room2 = """
There are two obvious exits: northeast and south.
A rough factory cat and a holy woman are standing here.
"""
print("woman", h.priest_target("woman", room2))

room3 = """
There are three obvious exits: northeast, southwest and southeast.
A godly man is standing here.
"""
print("godly", h.priest_target("man", room3))
