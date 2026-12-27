"""See whether the published disc host build contains the new tabs."""
from pathlib import Path

for path in (Path(r"C:\mud\disc.dll"), Path(r"C:\mud\host\app\disc.dll"), Path(r"C:\mud\host\bin\Release\net8.0-windows\disc.dll")):
    data = path.read_bytes()
    utf16 = data.decode("utf-16le", errors="ignore")
    utf8 = data.decode("utf-8", errors="ignore")
    print(path, path.stat().st_size, path.stat().st_mtime)
    for needle in ("Nicknames", "Aliases", "Reset", "Sell loot", "Loot", "reset-steps", "Get money from the backpack"):
        print(" ", needle, "utf16", needle in utf16, "utf8", needle in utf8)
