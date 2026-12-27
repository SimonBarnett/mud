from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
print(repr(text[-120:]))
print("prompt", text.rstrip().endswith(">"))
