"""Check shop people parsing. Sends no command."""
from pathlib import Path
import spectator

raw = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
print("PEOPLE", spectator.room_people(raw))
