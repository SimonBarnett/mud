"""Check reset step flags without sending MUD commands."""
import json
from pathlib import Path

import reset

print("money", reset.reset_step("money"))
print("train", reset.reset_step("train"))
path = Path(r"C:\mud\reset-steps.json")
data = json.loads(path.read_text(encoding="utf-8"))
data["train"] = False
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("train off", reset.reset_step("train"))
data["train"] = True
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("train on", reset.reset_step("train"))
