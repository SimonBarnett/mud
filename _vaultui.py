"""Verify the vault button opens the current vault. Sends no MUD command."""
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
PORT = 9335
OUT = Path(r"C:\mud\_vault-ui.png")
PROFILE = Path(r"C:\mud\_edge-vault")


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


def sse_vault() -> str:
    sock = socket.create_connection(("127.0.0.1", 8765), timeout=20)
    sock.settimeout(25)
    sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1:8765\r\nAccept: text/event-stream\r\n\r\n")
    buf = b""
    deadline = time.time() + 25
    while time.time() < deadline:
        chunk = sock.recv(65536)
        if not chunk:
            break
        buf += chunk
        if b"\n\n" in buf and b"data:" in buf:
            break
    sock.close()
    text = buf.decode("utf-8", errors="replace")
    for line in text.splitlines():
        if line.startswith("data:"):
            payload = json.loads(line[5:].strip())
            return str(payload.get("vaultHere") or "")
    raise RuntimeError("no SSE vaultHere")


def eval_js(sock: socket.socket, expression: str, mid: int) -> str:
    result = call(
        sock,
        "Runtime.evaluate",
        {"expression": expression, "returnByValue": True},
        mid=mid,
    )
    return str(result["result"]["result"].get("value") or "")


def main() -> None:
    print("SSE", repr(sse_vault()))
    proc = subprocess.Popen(
        [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={PROFILE}",
            "--window-size=1400,900",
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
        call(sock, "Page.navigate", {"url": "http://127.0.0.1:8765/"}, mid=3)
        time.sleep(10)
        print(
            "DEFAULT",
            eval_js(
                sock,
                """(() => {
                  const btn = document.getElementById('btn-drawer');
                  if (btn) btn.click();
                  const shown = document.querySelector('#tip-drawer .vaultbox.shown');
                  return JSON.stringify({
                    here: vaultHereNow,
                    vault: shown ? shown.dataset.vault : '',
                    open: btn && btn.classList.contains('open')
                  });
                })()""",
                4,
            ),
        )
        print(
            "JONAS",
            eval_js(
                sock,
                """(() => {
                  const btn = document.getElementById('btn-drawer');
                  if (btn && btn.classList.contains('open')) btn.click();
                  vaultHereNow = 'jonas';
                  if (btn) btn.click();
                  const shown = document.querySelector('#tip-drawer .vaultbox.shown');
                  const active = document.querySelector('#vault-links .hoverlink.active');
                  return JSON.stringify({
                    here: vaultHereNow,
                    vault: shown ? shown.dataset.vault : '',
                    link: active ? active.dataset.vault : '',
                    open: btn && btn.classList.contains('open')
                  });
                })()""",
                5,
            ),
        )
        shot = call(sock, "Page.captureScreenshot", {"format": "png"}, mid=6)
        OUT.write_bytes(base64.b64decode(shot["result"]["data"]))
        print("WROTE", OUT, OUT.stat().st_size)
    finally:
        proc.kill()


if __name__ == "__main__":
    main()
