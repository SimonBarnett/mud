"""Measure the live spectator header, map, and buttons."""
import base64
import json
import os
import socket
import struct
import subprocess
import time
import urllib.request
from pathlib import Path

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9334
OUT = Path(r"C:\mud\_spec-now.png")
PROFILE = Path(r"C:\mud\_edge-spec")


def ws_connect(path: str) -> socket.socket:
    sock = socket.create_connection(("127.0.0.1", PORT), 5)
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
    return sock


def send_frame(sock: socket.socket, text: str) -> None:
    payload = text.encode()
    mask = os.urandom(4)
    header = bytearray([0x81])
    length = len(payload)
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack(">H", length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack(">Q", length))
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    sock.sendall(header + mask + masked)


def recv_frame(sock: socket.socket) -> str:
    def read(n: int) -> bytes:
        buf = b""
        while len(buf) < n:
            chunk = sock.recv(n - len(buf))
            if not chunk:
                raise RuntimeError("socket closed")
            buf += chunk
        return buf

    first, second = read(2)
    length = second & 0x7F
    if length == 126:
        length = struct.unpack(">H", read(2))[0]
    elif length == 127:
        length = struct.unpack(">Q", read(8))[0]
    return read(length).decode()


def call(sock: socket.socket, method: str, params: dict | None = None, mid: int = 1) -> dict:
    send_frame(sock, json.dumps({"id": mid, "method": method, "params": params or {}}))
    while True:
        msg = json.loads(recv_frame(sock))
        if msg.get("id") == mid:
            return msg


EXPR = r"""(() => {
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      text: (el.innerText || '').trim(),
      display: s.display,
      visibility: s.visibility,
      top: Math.round(r.top),
      bottom: Math.round(r.bottom),
      left: Math.round(r.left),
      right: Math.round(r.right),
      width: Math.round(r.width),
      height: Math.round(r.height)
    };
  };
  const header = document.querySelector('header') || document.body;
  const fight = document.getElementById('fight');
  const status = document.getElementById('status');
  const plan = document.getElementById('plan');
  const map = document.getElementById('map');
  const side = document.querySelector('.side');
  const buttons = Array.from(document.querySelectorAll('.hover')).map((el) => box(el));
  const log = document.getElementById('log');
  const scrollW = log.offsetWidth - log.clientWidth;
  return JSON.stringify({
    scrollW,
    mapRightGap: Math.round(window.innerWidth - map.getBoundingClientRect().right),
    sideRightGap: Math.round(window.innerWidth - side.getBoundingClientRect().right),
    buttonClearsScroll: side.getBoundingClientRect().right <= (window.innerWidth - scrollW),
    mapClearsScroll: map.getBoundingClientRect().right <= (window.innerWidth - scrollW),
    mapButtonGap: Math.round(side.getBoundingClientRect().left - map.getBoundingClientRect().right),
    innerWidth: window.innerWidth,
    hpText: (document.getElementById('hpbar') || {}).innerText || '',
    header: box(header),
    fight: box(fight),
    status: box(status),
    plan: box(plan),
    map: box(map),
    mapDay: map.classList.contains('day'),
    mapBg: getComputedStyle(map).backgroundColor,
    bars: box(document.getElementById('bars')),
    hpbar: box(document.getElementById('hpbar')),
    gpbar: box(document.getElementById('gpbar')),
    xpbar: box(document.getElementById('xpbar')),
    hpFill: document.querySelector('#hpbar i') ? document.querySelector('#hpbar i').style.width : null,
    gpFill: document.querySelector('#gpbar i') ? document.querySelector('#gpbar i').style.width : null,
    xpFill: document.querySelector('#xpbar i') ? document.querySelector('#xpbar i').style.width : null,
    hpColor: document.querySelector('#hpbar i') ? getComputedStyle(document.querySelector('#hpbar i')).backgroundColor : null,
    gpColor: document.querySelector('#gpbar i') ? getComputedStyle(document.querySelector('#gpbar i')).backgroundColor : null,
    xpColor: document.querySelector('#xpbar i') ? getComputedStyle(document.querySelector('#xpbar i')).backgroundColor : null,
    hasHeader: !!document.querySelector('header'),
    side: box(side),
    buttons,
    logPadRight: getComputedStyle(document.getElementById('log')).paddingRight,
    logPadTop: getComputedStyle(document.getElementById('log')).paddingTop,
    logWidth: Math.round(document.getElementById('log').clientWidth),
    logTop: Math.round(document.getElementById('log').getBoundingClientRect().top),
    barsBottom: Math.round(document.getElementById('bars').getBoundingClientRect().bottom),
    logRight: Math.round(document.getElementById('log').getBoundingClientRect().right),
    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    bodyTextHasTitle: document.body.innerText.includes('Discworld spectator'),
    bodyTextHasLive: document.body.innerText.includes('Updates when a command'),
    bodyTextHasPlan: document.body.innerText.includes('Keypad planning is idle')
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
        sock = ws_connect(page["webSocketDebuggerUrl"].split(f":{PORT}", 1)[1])
        call(sock, "Page.enable", mid=1)
        call(sock, "Runtime.enable", mid=2)
        call(sock, "Network.enable", mid=3)
        call(sock, "Network.setCacheDisabled", {"cacheDisabled": True}, mid=4)
        call(sock, "Page.navigate", {"url": "http://127.0.0.1:8765/?v=pad"}, mid=5)
        value = None
        for i in range(20):
            time.sleep(0.5)
            metrics = call(
                sock,
                "Runtime.evaluate",
                {"expression": EXPR, "returnByValue": True},
                mid=10 + i,
            )
            value = metrics["result"]["result"].get("value")
            if value and "HP " in value and "HP —" not in value and '"scrollW"' in value:
                break
        print(value)
        shot = call(sock, "Page.captureScreenshot", {"format": "png"}, mid=40)
        OUT.write_bytes(base64.b64decode(shot["result"]["data"]))
        print("WROTE", OUT, OUT.stat().st_size)
    finally:
        proc.kill()


if __name__ == "__main__":
    main()
