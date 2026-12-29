import subprocess

ps = (
    "Get-CimInstance Win32_Process | "
    "Where-Object { $_.Name -match 'disc|python' } | "
    "ForEach-Object { '{0} {1}' -f $_.ProcessId, $_.CommandLine }"
)
out = subprocess.check_output(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
    creationflags=0x08000000,
    text=True,
    errors="replace",
)
for line in out.splitlines():
    low = line.lower()
    if "disc.exe" in low or "play_session" in low or "spectator" in low or "item_hunt" in low:
        print(line)
