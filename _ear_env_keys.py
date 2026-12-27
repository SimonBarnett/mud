import subprocess

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'bob-ear.exe' -or $_.ProcessId -eq 984 } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }; Get-Service ircBob -ErrorAction SilentlyContinue | ForEach-Object { 'service|{0}|{1}' -f $_.Name, $_.Status }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print(r.stderr)

# Print NSSM env KEY NAMES only.
n = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "$nssm = (Get-Command nssm -ErrorAction SilentlyContinue).Source; if (-not $nssm) { 'no-nssm' } else { foreach ($line in @(& $nssm get ircBob AppEnvironmentExtra 2>$null)) { if ($line -match '^([^=]+)=') { $Matches[1] } } }",
    ],
    capture_output=True,
    text=True,
)
print("--- nssm keys ---")
print(n.stdout)
print(n.stderr)
