import hunt_loop as h

text = h.send("list canteens", timeout=25)
plain = h.plain(text)
print(plain, flush=True)
if "please list" in plain.lower() or "what?" in plain.lower() or "no match" in plain.lower():
    text = h.send("list canteens & containers", timeout=25)
    print(h.plain(text), flush=True)
print("DONE", flush=True)
