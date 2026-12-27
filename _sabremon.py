"""Watch the hunt for halt, finish, or idle-out."""
import sys
import time
import traceback
from pathlib import Path

path = Path(sys.argv[1])
log = Path(__file__).with_name("sabremon-error.txt")
seen = 0
while True:
    try:
        text = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
        body = text.split("---", 2)[-1] if text.startswith("---") else text
        if len(body) < seen:
            seen = 0
        chunk = body[seen:]
        seen = len(body)
        for line in chunk.splitlines():
            low = line.lower().strip()
            if low.startswith("halt") or low.startswith("fault") or low == "done" or "idled out" in low:
                print(line, flush=True)
                raise SystemExit(0)
    except SystemExit:
        raise
    except Exception:
        log.write_text(traceback.format_exc(), encoding="utf-8")
    time.sleep(5)
