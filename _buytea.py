import re
import hunt_loop as h

bought = h.plain(h.send("buy er", timeout=25))
print(bought, flush=True)
low = bought.lower()
if "you buy" not in low:
    raise SystemExit
match = re.search(r"you buy (?:a |an |the )?(.+?) for", low)
name = match.group(1).strip() if match else "newbie healing tea"
print("NAME", name, flush=True)
opened = h.plain(h.send(f"open {name}", timeout=20))
print(opened, flush=True)
if "already open" not in opened.lower() and "you open" not in opened.lower() and "what?" in opened.lower():
    h.send("open bottle")
poured = h.plain(h.send(f"pour {name} into waterskin", timeout=20))
print(poured, flush=True)
print("DONE", flush=True)
