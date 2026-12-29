"""Check resumed hunt progress. No commands."""
import ctypes
import re
import time
from pathlib import Path

pid_text = Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else ""
print("pid", pid_text)
alive = False
if pid_text.isdigit():
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid_text))
    if handle:
        code = ctypes.c_ulong()
        ok = ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        alive = bool(ok) and code.value == 259
print("alive", alive)
print("LOG")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-4000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print("--- console ---")
print(plain[-1200:])
