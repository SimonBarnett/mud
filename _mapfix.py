from pathlib import Path
import daftjunk_minimap
import hunt_loop
import quow_map

raw = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
shop_raw = raw.rfind("swish little shop")
leave_raw = raw.find(">> 'north'", shop_raw)
print("raw leave", leave_raw, "shop", shop_raw)
cursor = leave_raw
for step in range(10):
    nxt = raw.find(">> '", cursor + 4)
    prefix = raw if nxt < 0 else raw[:nxt]
    block = daftjunk_minimap.room_block(prefix)
    fix = daftjunk_minimap.locate(prefix)
    placed = None
    if block:
        placed = quow_map.locate(prefix, block, lambda _t: daftjunk_minimap.arrival_command(block, prefix))
    cmd = ""
    if prefix.rstrip().endswith(">"):
        pass
    echo = raw[cursor: cursor + 40].splitlines()[0]
    print("---", step, echo)
    print("block", " ".join(block.split())[:200])
    print("fix", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
    if placed:
        print("quow", placed.get("x"), placed.get("y"), placed.get("name"), placed.get("room_id"))
    else:
        print("quow none")
    if nxt < 0:
        break
    cursor = nxt
