"""Kill one sailor. Slash with the short sword. Do not move."""
import re
import time
from pathlib import Path

OUT = Path(r"D:\mud\play-console.txt")
CMDS = Path(r"D:\mud\cmds.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def console() -> str:
    return ANSI.sub("", OUT.read_text(encoding="utf-8", errors="replace"))


def send(cmd: str) -> None:
    print(">", cmd, flush=True)
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")


before = console()
send("kill sailor")
spec_at = -1
deadline = time.time() + 90
while time.time() < deadline:
    text = console()
    fresh = text[len(before):] if text.startswith(before) else text[-4000:]
    low = fresh.lower()
    if "you kill" in low or ("cannot find any living" in low and "hp:" not in low[low.rfind("cannot find any living"):]):
        print(fresh[-900:], flush=True)
        raise SystemExit(0)
    if "what?" in low or "try something else" in low or "they are not here" in low:
        print(fresh[-600:], flush=True)
        raise SystemExit(2)
    hits = list(re.finditer(r"gp:\s*(\d+)", low))
    if hits and hits[-1].start() > spec_at and int(hits[-1].group(1)) >= 64:
        if "not fighting" in low[hits[-1].start():] or "can't muster" in low or "cannot muster" in low:
            spec_at = hits[-1].start()
        else:
            spec_at = len(low)
            send("slash sailor with short sword")
    time.sleep(0.4)
print(console()[-800:])
raise SystemExit(1)
