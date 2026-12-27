"""Stop the care procedure only. Leave the play session running."""
import subprocess
import time

subprocess.run(["taskkill", "/PID", "11632", "/F"], capture_output=True, text=True)
time.sleep(0.4)
out = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_grm\\.py|play_session\\.py' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(out)
