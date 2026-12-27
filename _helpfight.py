"""Help each fighting command and keep lines about weapons."""
import re
import hunt_loop as h

COMMANDS = [
    "bash", "beat", "berserk", "charge", "chop", "feint", "hack", "iai",
    "kick", "pierce", "punch", "riposte", "shove", "slash", "slice",
    "smash", "stab", "trip", "warcry",
]


def plain(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


for name in COMMANDS:
    chunk = plain(h.send(f"help {name}", timeout=25))
    start = chunk.rfind(f">> 'help {name}'")
    body = chunk[start:] if start >= 0 else chunk[-1500:]
    lines = []
    for line in body.splitlines():
        low = line.lower()
        if any(word in low for word in ("cutlass", "sword", "weapon", "syntax", "only be", "cannot", "can't")):
            lines.append(line.strip())
    print(f"== {name}", flush=True)
    print("\n".join(lines[:12]) if lines else body[-400:].strip(), flush=True)
