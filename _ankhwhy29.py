import daftjunk_minimap as m

starts = [(410, 144), (410, 130), (396, 116), (396, 102), (368, 116), (452, 200), (424, 158)]
walk = ["northwest", "northwest", "north", "northwest", "north", "northwest", "north", "northwest", "north", "northwest", "northwest"]
for start in starts:
    x, y = start
    print("START", start)
    ok = True
    for direction in walk:
        nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
        if not nxt:
            print("  FAIL", direction, "from", x, y)
            ok = False
            break
        x, y = nxt["x"], nxt["y"]
        print(f"  {direction:9} {x},{y}")
    print(" ", "OK" if ok else "STOP")
