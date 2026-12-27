import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind("alias spw southwest;southwest;south;east;east;east;south;south;southwest")
spw = plain.find(">> 'spw'", idx)
east = plain.find(">> 'east'", spw)
chunk = plain[spw:east]
# last room description markers
for phrase in ("obvious exit", "maze of stalls", "pulsing with the hustle", "part of the middle", "east side", "north side", "west side"):
    print(phrase, chunk.lower().rfind(phrase.lower()))
at = chunk.lower().rfind("obvious exit")
print("---LAST EXIT CONTEXT---")
print(chunk[max(0, at - 700):at + 250])
