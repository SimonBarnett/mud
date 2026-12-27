from pathlib import Path
p = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl")
data = p.read_bytes()[-1500:].decode("utf-8", "replace")
print(data)
print("size", p.stat().st_size)
