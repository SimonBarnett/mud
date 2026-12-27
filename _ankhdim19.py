import disc_db

saved = [d for d, _n in disc_db.load_route("Ankh")][356:]
walked = """
northeast east east east east east northeast north northeast northeast
northeast northeast northeast north north northeast north north north
northeast north east east southeast east east east east east east east
east east east east east southeast east east east southeast southeast
east southeast southeast south south south south south south south south
southwest south south southwest south south south south east east east
north southeast east east southeast east southeast southeast southeast
east east east northeast east
""".split()
print("saved", len(saved), "walked sample", len(walked))
# If saved omitted the opening northeast, saved should match walked[1:]
shift = walked[1:]
n = min(len(saved), len(shift))
mismatch = None
for i in range(n):
    if saved[i] != shift[i]:
        mismatch = i
        break
print("compare first", n, "mismatch", mismatch)
if mismatch is not None:
    print("saved ", saved[max(0, mismatch-3):mismatch+8])
    print("walked", shift[max(0, mismatch-3):mismatch+8])
else:
    print("saved prefix matches walked after the missing northeast")
print("saved head", saved[:20])
print("walk head", walked[:20])
