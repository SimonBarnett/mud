"""One settled step. Print the room that arrived after this command."""
import re
import sys
import time
import hunt_loop as h

ANSI = re.compile(r"\x1b\[[0-9;]*m")
cmd = " ".join(sys.argv[1:])
h.send(cmd, timeout=20)
# Keep reading until the exit line (or a shop result) sits after any queue.
deadline = time.time() + 20
last = ""
while time.time() < deadline:
    text = ANSI.sub("", h.console())
    at = text.rfind(f">> {cmd!r}")
    after = text[at:] if at >= 0 else ""
    low = after.lower()
    q = low.rfind("queued command")
    ex = low.rfind("obvious exit")
    if ex > q and ex >= 0:
        time.sleep(0.6)
        text = ANSI.sub("", h.console())
        at = text.rfind(f">> {cmd!r}")
        after = text[at:]
        if after == last:
            print(after[-1600:])
            sys.exit(0)
        last = after
    elif "you buy" in low or "what?" in low or "try something else" in low:
        print(after[-800:])
        sys.exit(0)
    time.sleep(0.3)
print(ANSI.sub("", h.console())[-1200:])
sys.exit(1)
