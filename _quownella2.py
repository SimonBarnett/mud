"""Print the latest Nella and vault room blocks from the console tail."""
from pathlib import Path
import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-400000:])
low = plain.lower()
for label, needle in (("NELLA", "nella"), ("VAULT", "iron-lined room"), ("BANK", "uncomfortable couches")):
    at = low.rfind(needle)
    print("====", label, at)
    if at >= 0:
        print(plain[max(0, at - 250) : at + 450])
        print()
