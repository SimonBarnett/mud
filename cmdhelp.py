import cmd1
cmds = "bash beat berserk chop hack pierce shove slash slice smash stab trip warcry kick punch charge".split()
for c in cmds:
    chunk = cmd1.one("syntax " + c, 18, 1.2)
    print("====", c)
    i = chunk.rfind(">> 'syntax")
    print(chunk[i:][-700:] if i >= 0 else chunk[-700:])
