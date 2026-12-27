from pathlib import Path
import re

p = Path(r"C:\mud\play-console.txt")
data = p.read_bytes()[-180000:]
text = re.sub(r"\x1b\[[0-9;]*m", "", data.decode("utf-8", "replace"))

for label, needle in (
    ("withdraw", ">> 'withdraw 3 royals'"),
    ("cloud", "A small cloud materialises"),
    ("life", "You feel like you have more life."),
    ("put royals", ">> 'put royals in pouch'"),
    ("deposit", ">> 'deposit all'"),
    ("balance", ">> 'balance'"),
    ("l po", ">> 'l po'"),
):
    idx = text.rfind(needle)
    print("=" * 20, label, idx)
    if idx >= 0:
        print(text[idx: idx + 700])
        print()
