"""Dump underdock ASCII maps from the last down through now."""
import hunt_loop as h

text = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
idx = text.rfind(">> 'down'")
chunk = text[idx:]
# keep command echoes and the following map/description/exits
lines = chunk.splitlines()
keep = []
for line in lines:
    if line.startswith(">> ") or "obvious exit" in line.lower() or line.strip().startswith(("+", "u", "~", "@", "B", "D")) or "underneath" in line.lower() or "ladder" in line.lower() or "civilisation" in line.lower():
        keep.append(line)
print("\n".join(keep[:400]))
print("---- total keep", len(keep))
