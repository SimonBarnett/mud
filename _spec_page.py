"""Wait for spectator and confirm the cancel button is served."""
import time
import urllib.request

for _ in range(25):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print("http", resp.status)
            print("stepcancel", 'id="stepcancel"' in body)
            print("handler", "stepcancel.addEventListener" in body)
            print("cancel fetch", body.count("/fullmap/cancel"))
            break
    except Exception as exc:
        print("wait", type(exc).__name__)
        time.sleep(0.6)
else:
    raise SystemExit("spectator did not answer")
