import re
import hunt_loop as h

# Earlier walk from the Fast Lane room that matches the current halt.
rows = []
pending = ""
with open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace") as handle:
    buf = []
    start = 0
    for number, line in enumerate(handle, start=1):
        if number < 336270:
            continue
        if number > 339200:
            break
        plain = h.plain(line)
        if plain.startswith(">> "):
            if buf:
                text = " ".join(buf)
                if "obvious exit" in text.lower():
                    low = text.lower()
                    at = low.find("there ")
                    exits = text[at:at+70] if at >= 0 else ""
                    title = text[:110]
                    rows.append((start, pending, title, exits))
            match = re.search(r">> '([^']+)'", plain)
            pending = match.group(1).strip().lower() if match else ""
            buf = []
            start = number
        else:
            buf.append(plain.strip())
print("rooms", len(rows))
for start, cmd, title, exits in rows[:25]:
    print(f"{start} {cmd}")
    print(" ", title)
    print(" ", exits)
