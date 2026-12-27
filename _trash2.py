"""Create trashloot2 and point the loot alias at it."""
import hunt_loop as h

alias = h.plain(h.send("alias loot", timeout=20))
print("ALIAS", " ".join(alias.split())[:400])
made = h.plain(h.send("nickname black rag as trashloot2", timeout=20))
print("MAKE", " ".join(made.split())[-200:])
shown = h.nickname_text("trashloot2")
print("TRASH2", shown)
if "black rag" not in shown.lower():
    raise SystemExit("trashloot2 missing black rag")
cmd = (
    "alias loot take all except trashloot&trashloot2 from every corpse;"
    "put unkept trinkets in satchel;"
    "pib unkept all except worn things&coins&trinkets;"
    "put shrapnel in backpack"
)
changed = h.plain(h.send(cmd, timeout=20))
print("SET", " ".join(changed.split())[-240:])
again = h.plain(h.send("alias loot", timeout=20))
print("ALIAS2", " ".join(again.split())[:400])
if "trashloot2" not in again.lower():
    raise SystemExit("loot alias missing trashloot2")
print("DONE")
