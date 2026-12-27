import time
from pathlib import Path

out = Path(r"D:\mud\play-console.txt")
cmds = Path(r"D:\mud\cmds.txt")
deadline = time.time() + 20
while time.time() < deadline:
    tail = out.read_text(encoding="utf-8", errors="replace")[-500:].lower()
    if "obscured" not in tail and "jump in front" not in tail:
        break
    time.sleep(0.3)
before = out.read_text(encoding="utf-8", errors="replace")
with cmds.open("a", encoding="utf-8", newline="\n") as handle:
    handle.write("north\n")
end = time.time() + 12
while time.time() < end:
    text = out.read_text(encoding="utf-8", errors="replace")
    fresh = text[len(before):] if text.startswith(before) else text[-1500:]
    if "obvious exit" in fresh.lower() or "your feet run away" in fresh.lower():
        print(fresh[-900:])
        raise SystemExit(0)
    time.sleep(0.3)
print(out.read_text(encoding="utf-8", errors="replace")[-700:])
