import re
from pathlib import Path
text = Path(r"C:\mud\play-console.txt").read_bytes()[-30000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
at = text.rfind(">> 'consider ")
print(text[at:at+500])
