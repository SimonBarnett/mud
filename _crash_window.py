from pathlib import Path

path = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
# read last ~2MB
data = path.read_bytes()
tail = data[-2_000_000:].decode("utf-8", "replace")
keys = (
    "h2 protocol",
    "surface channel failed",
    "stopped serving",
    "session.resume",
    "grok -r",
    "usage --json",
    "closing the local sessions",
    "agent-host daemon",
    "exited",
    "fatal",
    "crash",
)
print("unified bytes", len(data))
hits = []
for line in tail.splitlines():
    if "2026-12-26T18:3" in line or "2026-12-26T18:4" in line or "2026-12-26T18:5" in line:
        low = line.lower()
        if any(k.lower() in low for k in keys) or '"lvl":"error"' in line or '"lvl":"warn"' in line:
            # skip huge flag maps
            if "per-feature flags" in line:
                continue
            hits.append(line[:400])
print("hits", len(hits))
for h in hits[-80:]:
    print(h)
