import subprocess
from pathlib import Path

# recent terminals mentioning disc restart
root = Path(r"C:\Users\Administrator\.grok\agent-host\projects\C-mud\terminals")
# only check files modified after 18:45
import datetime
cutoff = datetime.datetime(2026, 12, 26, 18, 45).timestamp()
hits = []
for p in root.glob("*.txt"):
    try:
        if p.stat().st_mtime < cutoff:
            continue
    except OSError:
        continue
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        continue
    if "disc.exe" in text or "Stop-Process" in text or "_deploy_disc" in text or "CLICKED" in text:
        hits.append((p.stat().st_mtime, p.name, text[:1500]))
hits.sort()
print("terminal hits", len(hits))
for m, name, text in hits[-12:]:
    print("====", name, datetime.datetime.fromtimestamp(m).strftime("%H:%M:%S"))
    print(text[:800])
    print()

# event log application errors around grok/disc
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=(Get-Date).AddHours(-1)} -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'grok|disc.exe|agent-host' } | Select-Object -First 15 TimeCreated, Id, ProviderName, Message | Format-List"],
    capture_output=True, text=True, errors="replace",
)
print("=== events ===")
print(r.stdout[-4000:] if r.stdout else "(none)")
print("event exit", r.returncode)
