import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'look in backpack'")
print(plain[idx:idx+900])
print("---INV---")
i = plain.rfind(">> 'inv'")
print(plain[i:i+700])
print("---MEND AFTER SELL START---")
# any mend after the tools were put away
j = plain.rfind(">> 'put thread spool in pouch'")
tail = plain[j:]
print("mend count", tail.lower().count(">> 'mend"))
print("sell count", tail.lower().count("you sell"))
