"""List command writers after the sale. No commands."""
import subprocess
out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'python' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
