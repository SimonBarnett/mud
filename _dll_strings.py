from pathlib import Path

needles = [
    "disc-agent.log",
    "agent missing for 8 checks",
    "process check failed; keeping agent",
    "Agent restarted and resumed this session.",
]
for label, path in (
    ("live", Path(r"C:\mud\disc.dll")),
    ("app", Path(r"C:\mud\host\app\disc.dll")),
):
    data = path.read_bytes()
    print("==", label, path.stat().st_size)
    for n in needles:
        u16 = n.encode("utf-16le")
        u8 = n.encode("utf-8")
        print(n, "utf16", u16 in data, "utf8", u8 in data)
