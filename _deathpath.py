import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = raw[-250000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
# find last corpse of Barleyfold and print commands after the death room
idx = text.lower().rfind("corpse of barleyfold")
print("corpse idx", idx)
chunk = text[max(0, idx - 2500): idx + 800]
print(chunk)
print("\n===== COMMANDS AFTER DEATH =====")
after = text[idx:]
for m in re.finditer(r">> '([^']+)'", after):
    print(m.group(1))
