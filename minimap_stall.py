"""Wake the agent when the spectator minimap image is missing.

The page shows the alt text "City map" when img#citymap fails to load.
This watcher sends no Discworld commands.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

import ritual_stall

ROOT = Path(__file__).resolve().parent
MISSING = ROOT / "minimap-missing.json"
PIDFILE = ROOT / "minimap-stall.pid"
URL = "http://127.0.0.1:8765/minimap.png"
GRACE_SEC = 10
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def image_ok() -> bool:
    """True when the spectator returns a PNG minimap."""
    try:
        with urllib.request.urlopen(URL, timeout=30) as resp:
            data = resp.read()
            status = resp.status
    except Exception:
        return False
    return status == 200 and data.startswith(PNG_MAGIC) and len(data) > 100


def client_missing() -> bool:
    """True when the spectator page reported that the minimap image failed."""
    try:
        data = json.loads(MISSING.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(isinstance(data, dict) and data.get("missing"))


def missing() -> bool:
    return (not image_ok()) or client_missing()


def note_client(missing_now: bool) -> None:
    payload = {"missing": bool(missing_now), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    tmp = MISSING.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    tmp.replace(MISSING)


def main() -> None:
    PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
    bad_from = 0.0
    woke_at = 0.0
    try:
        while True:
            if missing():
                if bad_from == 0.0:
                    bad_from = time.time()
                elif time.time() - bad_from >= GRACE_SEC and time.time() - woke_at >= GRACE_SEC:
                    if not ritual_stall.WAKE.exists():
                        ritual_stall.wake("minimap", "missing minimap image")
                        woke_at = time.time()
            else:
                bad_from = 0.0
                woke_at = 0.0
            time.sleep(2)
    finally:
        try:
            if PIDFILE.exists() and PIDFILE.read_text(encoding="utf-8").strip() == str(os.getpid()):
                PIDFILE.unlink()
        except OSError:
            pass


if __name__ == "__main__":
    main()
    sys.exit(0)
