import re
from pathlib import Path
raw = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", raw)
# last consider man before a clubiai man in the recent hunt
at = text.rfind(">> 'consider man'")
print("at", at)
print(text[at:at+900])
print("----- mercenary -----")
at = text.rfind(">> 'consider mercenary'")
print(text[at:at+700])
