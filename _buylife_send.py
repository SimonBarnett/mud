import sys
import hunt_loop as h

cmds = sys.argv[1:]
if not cmds:
    raise SystemExit("no commands")
for cmd in cmds:
    print("SEND", cmd, flush=True)
    out = h.send(cmd, timeout=30)
    text = h.plain(out)
    print(text[-2500:], flush=True)
    print("---", flush=True)
print("DONE", flush=True)
