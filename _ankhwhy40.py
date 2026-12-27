import hunt_loop as h

plain = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
needles = [
    "One large house takes up the majority of this part of Dimwell",
    "downmarket section of Dimwell Street",
    "Like the rest of Dimwell Street",
    "Deep in the well-to-do section",
]
for needle in needles:
    at = plain.rfind(needle)
    flat = " ".join(plain[at:at+1100].split())
    ex = flat.lower().find("exits:")
    print(needle[:42])
    print(" ", flat[ex:ex+90] if ex >= 0 else flat[-120:])
