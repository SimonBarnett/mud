import pathlib, re, subprocess, sys
R = pathlib.Path(r"D:\mud")
log = R / "play-console.txt"
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def here():
    return ANSI.sub("", log.read_text(encoding="utf-8", errors="replace")[-3500:])


def exits(t):
    m = re.findall(r"obvious exits: ([^.]+)\.", t, re.I)
    if not m:
        return []
    raw = re.sub(r"\s+", " ", m[-1]).lower()
    return [p.strip() for p in re.split(r",\s*|\s+and\s+", raw) if p.strip()]


def go(line):
    print("SEND", line, flush=True)
    subprocess.run([sys.executable, str(R / "cmd1.py"), line, "35"], check=False)
    t = here()
    mark = ">> '" + line + "'"
    i = t.rfind(mark)
    print((t[i:] if i >= 0 else t)[-550:], flush=True)
    return t


for _ in range(16):
    t = here()
    if "oaken doors" in t.lower():
        print("AT DOORS", flush=True)
        break
    if "east" not in exits(t):
        print("STOP", exits(t), flush=True)
        break
    go("east")

if "oaken doors" in here().lower():
    go("south")
    print("ENTERED", flush=True)
else:
    print("MISSED", flush=True)
    sys.exit(1)
