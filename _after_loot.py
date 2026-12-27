from pathlib import Path
print("cmds")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-12:]))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-1600:].decode("utf-8", "replace")
print(raw)
print("--- agent ---")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace"))
