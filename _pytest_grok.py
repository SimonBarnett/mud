import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'pytest|usage --json|grok.exe' } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
