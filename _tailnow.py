from pathlib import Path
p = Path(r"C:\mud\play-console.txt")
data = p.read_bytes()
text = data[-12000:].decode("utf-8", "replace")
# strip ansi
import re
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
print(text[-8000:])
