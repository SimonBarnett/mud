import subprocess
r = subprocess.run(
    [r"C:\Python\Python312\python.exe", "-u", r"C:\mud\_qfil.py"],
    cwd=r"C:\mud",
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
    timeout=90,
)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
