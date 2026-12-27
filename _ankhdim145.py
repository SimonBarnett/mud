import urllib.parse
import urllib.request
from pathlib import Path

data = urllib.parse.urlencode(
    {"text": "Maudlin", "colour": "black", "map": "Ankh-Morpork"}
).encode()
req = urllib.request.Request("https://dw.daftjunk.com/search.php", data=data)
with urllib.request.urlopen(req, timeout=40) as res:
    body = res.read().decode("latin1", "replace")
Path(r"C:\mud\_ankh-maudlin-search.html").write_text(body, encoding="utf-8")
print(body)
