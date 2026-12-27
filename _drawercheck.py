"""Open the spectator Drawer tip and print its text."""
import json
import subprocess
import time
import urllib.request

import _specmeasure as spec

proc = subprocess.Popen(
    [
        spec.EDGE,
        "--headless=new",
        "--disable-gpu",
        f"--remote-debugging-port={spec.PORT}",
        f"--user-data-dir={spec.PROFILE}",
        "--window-size=1268,900",
        "http://127.0.0.1:8765/",
    ],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
try:
    ws = None
    for _ in range(30):
        try:
            pages = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{spec.PORT}/json", timeout=2).read())
            page = next(item for item in pages if item.get("type") == "page")
            ws = spec.ws_connect(page["webSocketDebuggerUrl"].split(str(spec.PORT), 1)[1])
            break
        except Exception:
            time.sleep(0.4)
    if ws is None:
        raise SystemExit("no page")
    spec.call(ws, "Runtime.enable", mid=1)
    time.sleep(8)
    expr = """(() => {
      const btn = document.getElementById('btn-drawer');
      if (!btn) return JSON.stringify({ok:false, reason:'missing button'});
      btn.click();
      const tip = document.getElementById('tip-drawer');
      const text = tip ? (tip.querySelector('.tiptext') || {}).textContent || '' : '';
      const open = btn.classList.contains('open');
      const display = tip ? getComputedStyle(tip).display : '';
      return JSON.stringify({ok:true, open, display, text});
    })()"""
    result = spec.call(ws, "Runtime.evaluate", {"expression": expr, "returnByValue": True}, mid=2)
    print(result.get("result", {}).get("result", {}).get("value"))
finally:
    proc.terminate()
