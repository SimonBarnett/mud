import subprocess

# Halt the Morpork command writer only. Leave play_session, spectator, and disc running.
r = subprocess.run(
    ["taskkill", "/PID", "13148", "/F"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
