"""Confirm the containers click sent no MUD command."""
from pathlib import Path

print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
