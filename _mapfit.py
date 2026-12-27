"""Measure the live map box, glyph block, and street footer."""
import json
import subprocess
import time
import urllib.request

import _specmeasure as spec

EXPR = r"""(() => {
  const map = document.getElementById('map');
  const pre = map.querySelector('pre');
  const street = document.getElementById('street');
  const bars = document.getElementById('bars');
  const box = (el) => {
    const r = el.getBoundingClientRect();
    return {top: Math.round(r.top), bottom: Math.round(r.bottom), width: Math.round(r.width), height: Math.round(r.height), text: (el.innerText || '').trim()};
  };
  const rows = (pre.innerText || '').split('\n');
  return JSON.stringify({
    map: box(map),
    pre: box(pre),
    street: box(street),
    bars: box(bars),
    rows: rows.length,
    cols: Math.max(...rows.map((row) => row.length)),
    atLine: rows.findIndex((row) => row.includes('@')),
    atCol: (rows.find((row) => row.includes('@')) || '').indexOf('@')
  });
})()"""


def main() -> None:
    proc = subprocess.Popen(
        [
            spec.EDGE,
            "--headless=new",
            "--disable-gpu",
            f"--remote-debugging-port={spec.PORT}",
            f"--user-data-dir={spec.PROFILE}",
            "--window-size=1268,900",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        tabs = None
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{spec.PORT}/json", timeout=2) as res:
                    tabs = json.loads(res.read().decode())
                break
            except OSError:
                time.sleep(0.25)
        if not tabs:
            raise SystemExit("no debugger")
        page = next(tab for tab in tabs if tab.get("type") == "page")
        sock = spec.ws_connect(page["webSocketDebuggerUrl"].split(f":{spec.PORT}", 1)[1])
        spec.call(sock, "Page.enable", mid=1)
        spec.call(sock, "Runtime.enable", mid=2)
        spec.call(sock, "Network.enable", mid=3)
        spec.call(sock, "Network.setCacheDisabled", {"cacheDisabled": True}, mid=4)
        spec.call(sock, "Page.navigate", {"url": "http://127.0.0.1:8765/?v=mapfit"}, mid=5)
        value = None
        for i in range(20):
            time.sleep(0.5)
            metrics = spec.call(sock, "Runtime.evaluate", {"expression": EXPR, "returnByValue": True}, mid=10 + i)
            value = metrics["result"]["result"].get("value")
            if value and '"rows"' in value and '"street"' in value:
                data = json.loads(value)
                if data.get("street", {}).get("text"):
                    break
        print(value)
    finally:
        proc.kill()


if __name__ == "__main__":
    main()
