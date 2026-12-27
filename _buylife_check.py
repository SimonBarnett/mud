from pathlib import Path
import subprocess
import time
import re

print("now", time.time())
for name in ("play-console.txt", "cmds.txt"):
    p = Path(r"C:\mud") / name
    st = p.stat()
    print(name, "size", st.st_size, "age_s", round(time.time() - st.st_mtime, 1))

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print("--- processes ---")
print(r.stdout)
if r.stderr:
    print("stderr", r.stderr)

def tail_bytes(path, n=12000):
    with open(path, "rb") as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - n))
        data = f.read()
    return data.decode("utf-8", "replace")

console = tail_bytes(r"C:\mud\play-console.txt", 20000)
plain = re.sub(r"\x1b\[[0-9;]*m", "", console)
print("--- console tail ---")
print(plain[-8000:])
print("--- cmds tail ---")
print(tail_bytes(r"C:\mud\cmds.txt", 1500))
