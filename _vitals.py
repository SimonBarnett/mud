import pathlib
import re
import spectator

text = pathlib.Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
print(spectator.fight_summary(text))
