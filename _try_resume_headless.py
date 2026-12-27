import subprocess
r = subprocess.run(
    [r"C:\Users\Administrator\.grok\bin\grok.exe", "-p", "Reply with the single word ok.", "-r", "06e71c5a-217d-4fcb-954f-89a45c6a4d49"],
    cwd=r"C:\mud",
    capture_output=True,
    text=True,
    timeout=60,
)
print("exit", r.returncode)
print("STDOUT", r.stdout[-2000:])
print("STDERR", r.stderr[-2000:])
