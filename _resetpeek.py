import hunt_loop as h
import reset

print("FIGHT", h.still_fighting(h.console()))
print("IN_BANK", reset.in_bank())
print("ROOM", " ".join(reset.room_text().split())[-400:])
text = h.plain(h.console()[-2500:])
print("QUEUED", "queued command" in text.lower()[-800:])
print("---TAIL---")
print(text[-1200:])
