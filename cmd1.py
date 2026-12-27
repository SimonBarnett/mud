import pathlib, re, sys, time
R = pathlib.Path(r"D:\mud")
log, cmds = R / "play-console.txt", R / "cmds.txt"
ANSI = re.compile(r"\x1b\[[0-9;]*m")

def tail():
    return ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))

def one(line, timeout=50, pause=3.0):
    b = log.stat().st_size
    cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    pat = ">> '" + line + "'"
    deadline = time.time() + timeout
    while time.time() < deadline:
        if log.stat().st_size > b + 2:
            time.sleep(pause)
            t = tail()
            i = t.rfind(pat)
            chunk = t[i:] if i >= 0 else t[-2500:]
            if "You kill" in chunk or "obvious exits" in chunk or chunk.rstrip().endswith(">"):
                print("===", line)
                print(chunk[-950:])
                return chunk
        time.sleep(0.2)
    print("TIMEOUT", line)
    return ""

if __name__ == "__main__":
    one(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 50)