"""Print what happened after the aborted trashloot rewrite."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
at = text.lower().rfind('nickname black rag&')
print(text[at : at + 1800] if at >= 0 else "missing")
print("---")
print("hunt still", "no")
