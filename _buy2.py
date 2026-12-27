import hunt_loop as h

print(h.plain(h.send("list brews for the new", timeout=25))[-1200:], flush=True)
for n in range(1, 3):
    bought = h.plain(h.send("buy er", timeout=25))
    print(f"BUY {n}", flush=True)
    print(bought[-700:], flush=True)
    low = bought.lower()
    if any(bad in low for bad in ("cannot", "not enough", "too poor", "what?", "don't have", "do not have")):
        break
    poured = h.plain(h.send("pour large ruby bottle into waterskin", timeout=20))
    print(f"POUR {n}", flush=True)
    print(poured[-500:], flush=True)
print("DONE", flush=True)
