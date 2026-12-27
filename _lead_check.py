import re
from pathlib import Path
text = Path(r"C:\mud\play-console.txt").read_bytes()[-2500:].decode("utf-8", "replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
print(plain)
