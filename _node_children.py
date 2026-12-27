import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 13952 -or $_.ProcessId -eq 13952 -or $_.ParentProcessId -eq 8548 } | ForEach-Object { '{0}|parent={1}|{2}' -f $_.ProcessId, $_.ParentProcessId, $_.Name }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print(r.stderr)
