"""Measure how quickly hunt commands are echoed."""
import time
from pathlib import Path

cmds = Path(r"C:\mud\cmds.txt")
console = Path(r"C:\mud\play-console.txt")
start_cmds = cmds.stat().st_size
start_console = console.stat().st_size
time.sleep(20)
end_cmds = cmds.read_text(encoding="utf-8", errors="replace")
new = end_cmds[start_cmds:]
print("new command bytes", cmds.stat().st_size - start_cmds)
print("new console bytes", console.stat().st_size - start_console)
print("commands:")
print(new)
print("log:")
print(Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-8:])
