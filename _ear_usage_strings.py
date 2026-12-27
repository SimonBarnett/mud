from pathlib import Path

dll = Path(r"C:\ai\bob\ear-net\4.0.0-netseat\bob-ear.dll")
data = dll.read_bytes()
# UTF-16LE and ASCII strings containing usage
needles = [b"usage --json", "usage --json".encode("utf-16le"), b"usage", "grok.exe".encode("utf-16le")]
for n in needles:
    print(n[:20], data.find(n))

text = data.decode("utf-16le", "ignore")
idx = 0
hits = 0
while hits < 20:
    i = text.find("usage", idx)
    if i < 0:
        break
    snippet = text[max(0, i - 40): i + 60].replace("\x00", "")
    if "json" in snippet or "grok" in snippet.lower() or "Grok" in snippet:
        print("U16", snippet)
        hits += 1
    idx = i + 5

ascii_text = data.decode("latin1", "ignore")
idx = 0
hits = 0
while hits < 20:
    i = ascii_text.find("usage --json", idx)
    if i < 0:
        break
    print("ASCII", ascii_text[max(0, i - 40): i + 40])
    hits += 1
    idx = i + 5
print("done")
