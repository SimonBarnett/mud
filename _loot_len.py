"""Measure the expanded loot alias. No commands."""
from __future__ import annotations

import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
# Last successful-looking loot take, if any.
for match in re.finditer(r">> 'loot'", plain):
    chunk = plain[match.start() : match.start() + 400]
    if "You get" in chunk or "take all except" in chunk:
        last_ok = match.start()
print("LAST LOOT WITH GET", plain.rfind("You get", 0, plain.rfind(">> 'loot'")))
at = plain.rfind(">> 'alias loot'")
print(plain[at : at + 700])

nicks = {}
for name in ("trashloot", "trashloot2", "trashloot3", "trashloot4"):
    marker = f"Nickname {name} expands to "
    pos = plain.rfind(marker)
    text = plain[pos + len(marker) :]
    end = text.find("\n>")
    body = " ".join(text[:end].split())
    if body.endswith("."):
        body = body[:-1]
    nicks[name] = body
    print(name, "len", len(body), "except" in body, "stolen" in body, "39;49m" in body)

expanded = (
    "take all except "
    + "&".join(nicks[name] for name in ("trashloot", "trashloot2", "trashloot3", "trashloot4"))
    + "&pennies&ankh-morpork pence from every corpse"
)
print("EXPANDED", len(expanded))
