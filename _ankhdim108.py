import urllib.request
import daftjunk_minimap as m
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
print("stamp", m.stamp(raw))
print("locate", {k: m.locate(raw).get(k) for k in ("map", "x", "y")})
data = urllib.request.urlopen("http://127.0.0.1:8765/minimap.png", timeout=20).read()
Path(r"C:\mud\_ankh-map-live.png").write_bytes(data)
print("png", len(data))
