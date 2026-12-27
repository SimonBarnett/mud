import re
from pathlib import Path
import quow_map

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
positions = [m.start() for m in re.finditer(r">> 'spw'", plain)]
print("SPW COUNT", len(positions), "LAST", positions[-3:])
idx = positions[-1]
east = plain.find(">> 'east'", idx)
print("LAST SPW BLOCK TAIL")
print(plain[max(idx, east - 1600):east])

quow_map.load()
start = "4c74df6f615791a23b9d9bd0d0492005543e857b"
dest = "a5df4b73f004d57d7ceab81bab38c168736d0c96"
path = quow_map.shortest_path(start, dest)
print("PATH", None if path is None else len(path))
print(path)
# also from spectator room
path2 = quow_map.shortest_path("ea99f3ee43cab7cd205f4c434db47c6001776fd9", dest)
print("PATH FROM EA", None if path2 is None else len(path2))
print(path2)
