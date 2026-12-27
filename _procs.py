import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    capture_output=True,
    text=True,
    creationflags=0x08000000,
)
print(r.stdout)
print(r.stderr)
