import daftjunk_minimap as m

path = [
    (480, 172, "northeast"),
    (494, 158, "northeast"),
    (508, 144, "northeast"),
    (522, 130, "north"),
    (522, 116, "north"),
    (522, 102, "northeast"),
    (536, 88, "north"),
]
x, y = 480, 172
print("start", x, y)
for _x, _y, direction in path:
    hit = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(f"{x},{y} {direction} -> {None if not hit else (hit['x'], hit['y'])}")
    if not hit:
        break
    x, y = hit["x"], hit["y"]
