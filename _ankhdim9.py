import daftjunk_minimap as m

path = [
    (172, 228, "southeast"),
    (186, 242, "southeast"),
    (200, 256, "southeast"),
    (214, 270, "east"),
    (228, 270, "east"),
    (242, 270, "east"),
    (256, 270, "northeast"),
    (270, 256, "east"),
    (284, 256, "east"),
    (298, 256, "east"),
    (312, 256, "northeast"),
    (326, 242, "east"),
    (340, 242, "east"),
    (354, 242, "east"),
]
for x, y, direction in path:
    hit = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(f"{x},{y} {direction} -> {None if not hit else (hit['x'], hit['y'], hit['kind'], hit.get('name'))}")

print("--- nearby from 228,270 ---")
for direction in ("west", "east", "southeast", "southwest", "northeast"):
    hit = m.snap("Ankh-Morpork", 228, 270, direction, "circle")
    print(direction, None if not hit else (hit["x"], hit["y"]))
