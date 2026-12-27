"""List live python command lines. No MUD commands."""
import subprocess

print(
    subprocess.check_output(
        [
            "powershell",
            "-NoProfile",
            "-WindowStyle",
            "Hidden",
            "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | Select-Object ProcessId,CommandLine | Format-List",
        ],
        text=True,
        errors="replace",
        creationflags=0x08000000,
    )
)
