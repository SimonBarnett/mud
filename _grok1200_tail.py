from pathlib import Path
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_bytes()[-800:].decode("utf-8", "replace")
print(text)
