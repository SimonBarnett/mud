import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind("northeast;northeast;northeast;northeast;east;east")
# find last obvious exit block before >> 'east'
east = plain.find(">> 'east'", idx)
print(plain[east-1800:east])
print("==== NORTH ====")
north = plain.find(">> 'north'", east)
print(plain[north:north+900])
print("==== SOUTH1 ====")
s1 = plain.find(">> 'south'", north)
print(plain[s1:s1+800])
