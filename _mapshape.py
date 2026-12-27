"""Print the current rendered map size."""
import spectator

raw = spectator.console_text()
drawn = spectator.render_map(raw)
rows = drawn.splitlines()
print("rows", len(rows))
print("cols", max((len(spectator.plain_text(row)) for row in rows), default=0))
for row in rows:
    print(spectator.plain_text(row))
