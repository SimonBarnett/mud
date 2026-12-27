import time
from pathlib import Path

log = Path(r"D:\mud\play-console.txt")
mark = log.stat().st_size
Path(r"D:\mud\cmds.txt").open("a", encoding="utf-8", newline="\n").write("flee\n")
end = time.time() + 20
chunk = ""
while time.time() < end:
    text = log.read_text(encoding="utf-8", errors="replace")
    if len(text) < mark:
        mark = 0
    chunk = text[mark:]
    low = chunk.lower()
    if ">> 'flee'" in chunk and (
        "obvious exit" in low or "feet run" in low or "what?" in low or "fail" in low or "cannot" in low
    ):
        time.sleep(0.6)
        chunk = log.read_text(encoding="utf-8", errors="replace")[mark:]
        break
    time.sleep(0.25)
print(chunk[-900:])
