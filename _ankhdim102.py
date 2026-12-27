import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
print("locate", m.locate(text))
print("snap sw from 676,634", m.snap("Ankh-Morpork", 676, 634, "southwest", "circle"))
print("snap s from 676,634", m.snap("Ankh-Morpork", 676, 634, "south", "circle"))
print("snap sw from 662,648", m.snap("Ankh-Morpork", 662, 648, "southwest", "circle"))
print("snap s from 662,648", m.snap("Ankh-Morpork", 662, 648, "south", "circle"))
print("snap sw from 690,648", m.snap("Ankh-Morpork", 690, 648, "southwest", "circle"))
print("landmark", m.landmark(m.room_block(text)))
print("block:")
print(m.room_block(text)[-800:])
