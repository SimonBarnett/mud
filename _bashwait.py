import pathlib, re, time
log = pathlib.Path(r"D:\mud\play-console.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
deadline = time.time() + 25
while time.time() < deadline:
    t = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
    i = t.rfind("bash farmer")
    if i >= 0:
        chunk = t[i:]
        if "You " in chunk or "cannot" in chunk.lower() or "You kill" in chunk:
            time.sleep(1.5)
            t = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
            print(t[t.rfind("bash farmer"):][-900:])
            break
    time.sleep(0.4)
else:
    t = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
    print(t[-500:])
