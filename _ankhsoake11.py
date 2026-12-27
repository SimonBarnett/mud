import hunt_loop as h

plain = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
print("can be seen", plain.lower().count("ankh bridge can be seen"))
print("just discernible", plain.lower().count("ankh bridge is just discernible"))

# neighbors of candidate rooms using real centres
rooms = [
    (214, 480), (228, 480), (242, 480), (256, 479),
    (186, 494), (200, 494), (201, 495), (228, 494), (229, 495),
    (200, 508), (201, 509), (214, 508), (215, 509), (228, 508), (229, 509),
    (214, 522), (215, 523), (172, 493), (256, 507), (270, 493),
]
print("candidates", rooms)
