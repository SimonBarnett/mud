import re
import hunt_loop as h

# Read a slice of the console around the earlier Grunefair bend.
raw = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace")
# line-oriented scan is slow but this slice is small if we seek by reading all? 
# Use the already-known region by reading the file in chunks via line numbers.
lines = []
with open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace") as handle:
    for number, line in enumerate(handle, start=1):
        if 335805 <= number <= 336200:
            lines.append(h.plain(line).rstrip())
        elif number > 336200:
            break
text = "\n".join(lines)
for match in re.finditer(r">> '([^']+)'", text):
    print(match.group(1))
print("--- rooms ---")
plain = " ".join(text.split())
for bit in plain.split(">>"):
    if "obvious exit" in bit.lower():
        low = bit.lower()
        at = low.find("there are")
        if at < 0:
            at = low.find("there is")
        print(bit[max(0, at):at+80])
        print(" ", bit[:140])
