"""Ask the disc.exe Research tab a question and save the result.

The agent writes C:\\mud\\research\\request.json. disc.exe runs the Google AI
lookup, saves C:\\mud\\research\\latest.txt, and writes status.json.
Pass current skills or other game state with --context or --context-file.
"""

from __future__ import annotations

import argparse
import json
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / "research"
REQUEST = FOLDER / "request.json"
STATUS = FOLDER / "status.json"
LATEST = FOLDER / "latest.txt"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--context", default="")
    parser.add_argument("--context-file", default="")
    parser.add_argument("--timeout", type=float, default=90)
    args = parser.parse_args()
    context = args.context
    if args.context_file:
        context = Path(args.context_file).read_text(encoding="utf-8")
    FOLDER.mkdir(parents=True, exist_ok=True)
    request_id = uuid.uuid4().hex
    payload = {"id": request_id, "query": args.query, "context": context}
    tmp = FOLDER / "request.tmp"
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    tmp.replace(REQUEST)
    deadline = time.time() + args.timeout
    while time.time() < deadline:
        if STATUS.exists():
            try:
                status = json.loads(STATUS.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                status = {}
            if status.get("id") == request_id and status.get("state") in {"done", "error"}:
                print(status.get("state"))
                print(status.get("detail", ""))
                if status.get("state") == "done" and LATEST.exists():
                    print(LATEST.read_text(encoding="utf-8"))
                    return 0
                return 1
        time.sleep(0.5)
    print("timeout")
    print("disc.exe must be running to use the research tool")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
