from pathlib import Path
import json
import subprocess

p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
last = []
with p.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if '"pid":13772' in line or '"pid":8120' in line:
            last.append(line)
print("matching", len(last))
for line in last[-15:]:
    try:
        obj = json.loads(line)
        print(obj.get("ts"), obj.get("pid"), obj.get("lvl"), obj.get("sid"), obj.get("msg"), str(obj.get("ctx"))[:200])
    except Exception:
        print(line[:240])

r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 5536 -or $_.ProcessId -eq 5536 -or $_.Name -eq 'grok.exe' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True)
print("=== now ===")
print(r.stdout)
