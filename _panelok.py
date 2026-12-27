"""Check spectator panels still find the latest replies."""
import spectator

raw = spectator.console_text()
panels = spectator.panel_texts(raw)
print("inv", panels["inv"].splitlines()[0][:80])
print("score", panels["score"].splitlines()[0][:80])
print("pack", panels["pack"].splitlines()[0][:80])
print("day", spectator.map_is_day(raw))
summary = spectator.fight_summary(raw)
print("fight", summary["fight"], summary["hp_pct"])
print("street", spectator.current_street(raw))
print("people", spectator.room_people(raw)[:6])
