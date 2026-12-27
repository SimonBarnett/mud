import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "$paths = @(); foreach ($p in @('C:\\ai\\bob\\nssm.exe','C:\\ai\\bob\\tools\\nssm.exe','C:\\Program Files\\nssm\\nssm.exe')) { if (Test-Path $p) { $paths += $p } }; Get-ChildItem -Path 'C:\\ai\\bob' -Filter nssm.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 5 -ExpandProperty FullName; '---'; $paths; '---'; (Get-CimInstance Win32_Service -Filter \"Name='ircBob'\").PathName",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print(r.stderr)
