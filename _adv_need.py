import pathlib, re, time

R = pathlib.Path(r"C:\mud")
log, cmds = R / "play-console.txt", R / "cmds.txt"
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def one(line, timeout=25, pause=2.2):
    before = log.stat().st_size
    with cmds.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
    pat = ">> '" + line + "'"
    deadline = time.time() + timeout
    while time.time() < deadline:
        if log.stat().st_size > before + 2:
            time.sleep(pause)
            text = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
            i = text.rfind(pat)
            chunk = text[i:] if i >= 0 else text[-2000:]
            low = chunk.lower()
            if (
                chunk.rstrip().endswith(">")
                or "you advance" in low
                or "not at a high enough" in low
                or "not enough" in low
                or "cannot" in low
                or "don't know" in low
                or "do not know" in low
            ):
                return chunk
        time.sleep(0.15)
    return "TIMEOUT"


targets = [
    ("crafts.smithing", 10),
    ("crafts.smithing.black", 10),
    ("crafts.smithing.black.weapons", 10),
    ("crafts.smithing.black.armour", 10),
    ("adventuring.evaluating", 5),
    ("adventuring.evaluating.weapons", 5),
    ("adventuring.evaluating.armour", 5),
]

for skill, goal in targets:
    for _ in range(goal):
        chunk = one("advance " + skill)
        match = re.search(r"from (\d+) to (\d+)", chunk)
        if match:
            now = int(match.group(2))
            print(f"{skill} {match.group(1)} -> {now}", flush=True)
            if now >= goal:
                break
            continue
        lines = [
            ln.strip()
            for ln in chunk.splitlines()
            if ln.strip() and not ln.strip().startswith(">")
        ]
        print("STOP", skill, flush=True)
        print("\n".join(lines[-8:]), flush=True)
        break
