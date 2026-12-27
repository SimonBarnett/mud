"""Finish the current sailor fight. Do not move."""
import re
import time
from pathlib import Path

OUT = Path(r"D:\mud\play-console.txt")
CMDS = Path(r"D:\mud\cmds.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def console() -> str:
    return ANSI.sub("", OUT.read_text(encoding="utf-8", errors="replace"))


def send(cmd: str) -> str:
    before = console()
    print(">", cmd, flush=True)
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    token = f">> {cmd!r}"
    deadline = time.time() + 20
    while time.time() < deadline:
        text = console()
        fresh = text[len(before):] if text.startswith(before) else text[-2500:]
        if token in fresh and fresh.rstrip().endswith(">"):
            time.sleep(0.3)
            text = console()
            fresh = text[len(before):] if text.startswith(before) else text[-2500:]
            return fresh[fresh.rfind(token):]
        time.sleep(0.25)
    return console()[-800:]


mark = len(console())
spec_at = -1
deadline = time.time() + 80
while time.time() < deadline:
    fresh = console()[mark:]
    low = fresh.lower()
    whole = low
    if "you kill" in low:
        print("KILLED", flush=True)
        break
    hp = list(re.finditer(r"hp:\s*(\d+)", whole))
    if hp and int(hp[-1].group(1)) < 400:
        send("flee")
        print("FLEE", flush=True)
        raise SystemExit(3)
    hits = list(re.finditer(r"gp:\s*(\d+)", whole))
    if hits and hits[-1].start() > spec_at and int(hits[-1].group(1)) >= 64:
        if "not fighting" in whole[hits[-1].end():] or "cannot find any living" in whole[hits[-1].end():]:
            break
        spec_at = len(whole) + 5
        send("slash sailor with short sword")
    time.sleep(0.4)
else:
    print("HALT fight", flush=True)
    raise SystemExit(2)

chunk = send("get all from corpse")
got = ""
for line in chunk.splitlines():
    if "you get" in line.lower() and "from" in line.lower():
        got = line
if got:
    body = re.sub(r"(?i)^you get\s+", "", got)
    body = re.sub(r"(?i)\s+from the .*$", "", body).replace(" and ", ", ")
    for part in body.split(","):
        name = re.sub(r"^(?:a |an |some )", "", part.strip().rstrip("."), flags=re.I)
        if name:
            send(f"put {name} in backpack")
send("bury corpse")
print("BURIED", flush=True)
