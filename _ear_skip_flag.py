from pathlib import Path

data = Path(r"C:\ai\bob\ear-net\4.0.0-netseat\bob-ear.dll").read_bytes()
text = data.decode("utf-16le", "ignore")
for needle in ("BOB_EAR_SKIP_GROK", "BOB_GROK_USAGE", "grok:usage"):
    idx = 0
    print("===", needle)
    while True:
        i = text.find(needle, idx)
        if i < 0:
            break
        snippet = text[i: i + 80]
        clean = "".join(ch if 32 <= ord(ch) < 127 else "|" for ch in snippet)
        print(clean)
        idx = i + len(needle)
