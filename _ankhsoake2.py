import hunt_loop as h

text = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
for phrase in ("end of The Soake", "clamber up the ladder", "worn wooden ladder"):
    print(phrase, text.lower().count(phrase.lower()))
idx = text.lower().rfind("this is the end of the soake")
print("last soake end", idx)
if idx >= 0:
    print(text[max(0, idx - 500) : idx + 700])
print("===== LADDER =====")
idx = text.lower().rfind("clamber up the ladder")
print("last climb", idx)
if idx >= 0:
    print(text[max(0, idx - 200) : idx + 900])
