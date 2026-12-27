import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
at = text.rfind(">> 'look satchel'")
print(text[at:at+700] if at >= 0 else "no satchel")
print("---PURSE---")
p = text.rfind("Your purse contains")
print(text[p:p+220])
print("---LAST SOLD BLOCK---")
s = text.rfind(">> 'sell silver")
print(text[s:s+500])
