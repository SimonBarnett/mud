import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -in 3328,1148,12800,15404 -or $_.CommandLine -match 'usage --json' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print(r.stderr)
