from pathlib import Path
import hunt_loop

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
at = text.rfind(">> 'list'")
chunk = text[at:] if at >= 0 else ""
print(chunk[:3500])
print("---HITS---")
for line in chunk.splitlines():
    low = line.lower()
    if any(w in low for w in ("greave", "gauntlet", "steel", "for sale", ">>")):
        print(line)
