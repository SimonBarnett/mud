import re
import hunt_loop as h
import daftjunk_minimap as m

text = h.plain(h.console_tail(400000))
# Recent movement rooms: command echo then the following room title line.
chunks = re.split(r"\n>> ", text)
print("chunks", len(chunks))
shown = 0
for chunk in chunks[-40:]:
    cmd = chunk.split("\n", 1)[0][:40]
    body = " ".join(chunk.split())
    low = body.lower()
    if "obvious exit" not in low and "do come again" not in low:
        print("CMD", cmd, "|", body[:140])
        continue
    at = low.find("obvious exit")
    exits = body[at:at+70]
    title = body[:160]
    print("CMD", cmd)
    print(" ", title)
    print(" ", exits)
    shown += 1
print("shown", shown)

print("--- rooms 90-360 ---")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 90 <= r["x"] <= 360 and 250 <= r["y"] <= 380:
        print(r["x"], r["y"], r["kind"], r.get("name"))
