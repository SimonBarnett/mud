import pathlib, re, time
log = pathlib.Path(r"D:\mud\play-console.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
deadline = time.time() + 90
while time.time() < deadline:
    t = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
    i = t.rfind("bash farmer")
    chunk = t[i:] if i >= 0 else t[-800:]
    if "You kill" in chunk:
        print(chunk[-600:])
        break
    time.sleep(1)
else:
    print("STILL")
    print(ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))[-400:])
