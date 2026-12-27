import cmd1
for i in range(40):
    t = cmd1.one("advance fighting.melee.sword", 14, 1.4)
    flat = " ".join(t.split())
    j = flat.rfind("advance fighting.melee.sword")
    bit = flat[j:j+240] if j >= 0 else flat[-200:]
    print(i, bit)
    if "you advance" not in bit.lower():
        print("STOP")
        break
