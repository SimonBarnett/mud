"""Check room_block keeps the room after a fight command and drops it after a move."""
import daftjunk_minimap

wrapped = (
    ">> 'west'\n"
    "This is the southern edge of Unreal Estate.\n"
    "There are five obvious exits: northeast, north, west, east and\n"
    "northwest.\n"
    "A street lamp is emitting a grimy light here.\n"
    "> \n"
    ">> 'consider dog'\n"
    "The dog is a lot weaker than you.\n"
    "> \n"
)
moved = wrapped + ">> 'east'\nYou walk east.\n> \n"
block = daftjunk_minimap.room_block(wrapped)
print("WRAPPED", "northwest." in block, "consider" not in block, len(block))
print("MOVED", repr(daftjunk_minimap.room_block(moved)))
live = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
live_block = daftjunk_minimap.room_block(live)
print("LIVE_BLOCK", len(live_block), " ".join(live_block.split())[:160])
fix = daftjunk_minimap.locate(live)
print("FRESH", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
