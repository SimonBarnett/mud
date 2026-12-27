from pathlib import Path

path = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
data = path.read_bytes()
# whole file is ~3MB, fine
text = data.decode("utf-8", "replace")
print("=== session.resume.started for mud session ===")
for line in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in line and "session.resume.started" in line:
        # ts and pid
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid)
print("=== h2 / surface for mud session ===")
for line in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in line and ("h2 protocol" in line or "surface channel failed" in line):
        ts = line.split('"ts":"', 1)[1][:23]
        pid = line.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid, line[line.find('"msg"'):line.find('"msg"')+80])
