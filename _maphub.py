"""Show the room text where placement jumped to Hubwards Gate."""
from pathlib import Path
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
chunk = text[:34740803]
plain = hunt_loop.plain(chunk[-2500:])
print(plain[-1800:])
