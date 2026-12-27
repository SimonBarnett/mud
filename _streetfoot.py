"""Measure the spectator street footer colors and layout."""
import base64
import json
import os
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

import _specmeasure as spec

EDGE = spec.EDGE
PORT = 9335
OUT = Path(r"C:\mud\_spec-now.png")
PROFILE = Path(r"C:\mud\_edge-spec2")

EXPR = r"""(() => {
  const street = document.getElementById('street');
  const map = document.getElementById('map');
  const bars = document.getElementById('bars');
  const log = document.getElementById('log');
  const ss = getComputedStyle(street);
  const sr = street.getBoundingClientRect();
  const mr = map.getBoundingClientRect();
  const br = bars.getBoundingClientRect();
  const scrollW = log.offsetWidth - log.clientWidth;
  return JSON.stringify({
    text: (street.innerText || '').trim(),
    bg: ss.backgroundColor,
    color: ss.color,
    font: ss.font,
    streetTop: Math.round(sr.top),
    streetBottom: Math.round(sr.bottom),
    streetLeft: Math.round(sr.left),
    streetRight: Math.round(sr.right),
    streetHeight: Math.round(sr.height),
    streetWidth: Math.round(sr.width),
    mapTop: Math.round(mr.top),
    mapBottom: Math.round(mr.bottom),
    mapLeft: Math.round(mr.left),
    mapRight: Math.round(mr.right),
    mapWidth: Math.round(mr.width),
    barsTop: Math.round(br.top),
    footerInsideMap: sr.bottom <= mr.bottom + 1 && sr.top >= mr.top && sr.left >= mr.left - 1 && sr.right <= mr.right + 1,
    footerAtMapBottom: Math.abs(mr.bottom - sr.bottom) <= 2,
    barsBelowMap: br.top >= mr.bottom - 1,
    mapClearsScroll: mr.right <= (window.innerWidth - scrollW),
    scrollW,
    innerWidth: window.innerWidth,
    hpText: (document.getElementById('hpbar') || {}).innerText || ''
  });
})()"""


def main() -> None:
    proc = subprocess.Popen(
        [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={PROFILE}",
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
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json", timeout=2) as res:
                    tabs = json.loads(res.read().decode())
                break
            except OSError:
                time.sleep(0.25)
        if not tabs:
            raise SystemExit("no debugger")
        page = next(tab for tab in tabs if tab.get("type") == "page")
        sock = socket.create_connection(("127.0.0.1", PORT), 5)
        path = page["webSocketDebuggerUrl"].split(f":{PORT}", 1)[1]
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{PORT}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode())
        data = b""
        while b"\r\n\r\n" not in data:
            data += sock.recv(4096)
        if b"101" not in data.split(b"\r\n", 1)[0]:
            raise RuntimeError(data[:200])
        spec.call(sock, "Page.enable", mid=1)
        spec.call(sock, "Runtime.enable", mid=2)
        spec.call(sock, "Network.enable", mid=3)
        spec.call(sock, "Network.setCacheDisabled", {"cacheDisabled": True}, mid=4)
        spec.call(sock, "Page.navigate", {"url": "http://127.0.0.1:8765/?v=streetfoot"}, mid=5)
        value = None
        for i in range(24):
            time.sleep(0.5)
            metrics = spec.call(
                sock,
                "Runtime.evaluate",
                {"expression": EXPR, "returnByValue": True},
                mid=10 + i,
            )
            value = metrics["result"]["result"].get("value")
            if value and '"text"' in value and "HP " in value and "HP —" not in value:
                data = json.loads(value)
                if data.get("text"):
                    break
        print(value)
        shot = spec.call(sock, "Page.captureScreenshot", {"format": "png"}, mid=40)
        OUT.write_bytes(base64.b64decode(shot["result"]["data"]))
        print("WROTE", OUT, OUT.stat().st_size)
    finally:
        proc.kill()


if __name__ == "__main__":
    main()
