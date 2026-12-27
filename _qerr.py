import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
at = text.rfind("as trashloot")
print(repr(text[at - 80 : at + 20]))
# successful take after a recent shloot
i = text.rfind("You get a set of silk underwear")
print("---TAKE---")
print(text[i - 120 : i + 200])
print("junk in nick query", ">. >." in text[text.rfind(">> 'nickname trashloot'") : text.rfind(">> 'nickname trashloot'") + 1800])
