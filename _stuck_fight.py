"""Inspect the stalled thief fight. No commands."""
import re
import time
from pathlib import Path

import hunt_loop as h

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-30000:].decode("utf-8", errors="replace")
plain = h.plain(raw)
idx = plain.rfind(">> 'consider thief'")
chunk = plain[idx:] if idx >= 0 else plain[-4000:]
print(chunk)
print("--- flags ---")
tail = h.plain(h.console_tail())
print("still_fighting tail", h.still_fighting(tail))
print("still_fighting chunk", h.still_fighting(chunk))
print("target_lost", h.target_lost(chunk, "thief"))
print("hp", h.hp_pair(tail[-5000:]))
print("console age", time.time() - Path(r"C:\mud\play-console.txt").stat().st_mtime)
print("cmds age", time.time() - Path(r"C:\mud\cmds.txt").stat().st_mtime)
print("log age", time.time() - Path(r"C:\mud\mapgo.log").stat().st_mtime)
# last combat-ish lines
for line in chunk.splitlines():
    low = line.lower()
    if any(k in low for k in ("hp:", "you kill", "leaves", "not fighting", "feint", "thief", "prepare", "cannot find")):
        print("L", line[:180])
