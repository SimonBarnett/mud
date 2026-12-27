"""Confirm the horse was not killed. Sends no commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = raw[-180000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text).replace("39;49m", "")
low = text.lower()
for needle in (
    "you kill the blood bay",
    "you kill the horse",
    "corpse of a blood bay",
    "corpse of the blood bay",
    "blood bay horse is dead",
    "clubiai horse",
    "cannot find any living thing matching \"horse\"",
):
    print(needle, low.rfind(needle))
at = low.rfind("consider horse")
print("---CONSIDER ROOM---")
print(text[max(0, at-900):at+200])
print("---LAST ROOM---")
exit_at = low.rfind("obvious exit")
print(text[max(0, exit_at-500):exit_at+280])
