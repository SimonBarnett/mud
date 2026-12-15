"""Spectator page. Pushes the log whenever a command or screen is written."""
import json
import re
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(r"D:\mud")
LOG = ROOT / "play-console.txt"
PORT = 8765

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Barleyfold — spectator</title>
<style>
  body { margin: 0; background: #12140f; color: #d7d2c4; font: 15px/1.45 Consolas, monospace; }
  header { position: sticky; top: 0; padding: 12px 16px; background: #1c2118; border-bottom: 1px solid #3a4230; }
  h1 { margin: 0; font-size: 16px; color: #e6d39a; }
  p { margin: 4px 0 0; color: #8d927f; }
  #log { padding: 16px; white-space: pre-wrap; }
  .cmd { color: #f0d060; background: #2a2614; display: block; margin: 10px 0 4px; padding: 2px 6px; }
</style>
</head>
<body>
<header>
  <h1>Discworld spectator — Barleyfold</h1>
  <p id="status">Waiting for the next command or screen.</p>
</header>
<div id="log">(waiting for the game)</div>
<script>
const log = document.getElementById('log');
const status = document.getElementById('status');
const source = new EventSource('/events');
source.onopen = () => { status.textContent = 'Live. Updates when a command is sent or the screen changes.'; };
source.onerror = () => { status.textContent = 'Reconnecting…'; };
source.onmessage = (event) => {
  log.innerHTML = JSON.parse(event.data);
  window.scrollTo(0, document.body.scrollHeight);
};
</script>
</body>
</html>
"""


# Standard and bright ANSI colours. Black is lifted so it stays visible on the dark page.
FG = {
    30: "#5c564c", 31: "#e07060", 32: "#7dba6a", 33: "#e6c15a",
    34: "#7aa2e3", 35: "#c58ad4", 36: "#6ec4c4", 37: "#e8e2d6",
    90: "#8a8478", 91: "#ff8b7a", 92: "#9be08a", 93: "#ffe08a",
    94: "#a9c4ff", 95: "#e2b0f0", 96: "#9aeeee", 97: "#ffffff",
}
BG = {
    40: "#1a1814", 41: "#6a2820", 42: "#244820", 43: "#6a5418",
    44: "#1c3058", 45: "#4a2858", 46: "#1a4848", 47: "#3a3830",
    100: "#2a2824", 101: "#8a3830", 102: "#346830", 103: "#8a7428",
    104: "#2c4070", 105: "#6a3870", 106: "#2a5858", 107: "#5a5850",
}
TOKEN = re.compile(r"\x1b\[([0-9;]*)m|(?<![A-Za-z0-9])((?:\d{1,3};)*\d{1,3})m")


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xterm(n: int) -> str:
    if n < 16:
        base = [30, 31, 32, 33, 34, 35, 36, 37, 90, 91, 92, 93, 94, 95, 96, 97]
        return FG[base[n]]
    if n < 232:
        n -= 16
        r, g, b = n // 36, (n // 6) % 6, n % 6
        step = (0, 95, 135, 175, 215, 255)
        return f"#{step[r]:02x}{step[g]:02x}{step[b]:02x}"
    grey = 8 + (n - 232) * 10
    return f"#{grey:02x}{grey:02x}{grey:02x}"


def apply_sgr(params: str, fg: str | None, bg: str | None, bold: bool):
    parts = [int(p) for p in params.split(";") if p != ""] or [0]
    i = 0
    while i < len(parts):
        code = parts[i]
        if code == 0:
            fg, bg, bold = None, None, False
        elif code == 1:
            bold = True
        elif code == 22:
            bold = False
        elif code == 39:
            fg = None
        elif code == 49:
            bg = None
        elif code in FG:
            fg = FG[code]
        elif code in BG:
            bg = BG[code]
        elif code in (38, 48) and i + 1 < len(parts):
            if parts[i + 1] == 5 and i + 2 < len(parts):
                colour = xterm(parts[i + 2])
                i += 2
            elif parts[i + 1] == 2 and i + 4 < len(parts):
                colour = f"#{parts[i+2]:02x}{parts[i+3]:02x}{parts[i+4]:02x}"
                i += 4
            else:
                i += 1
                continue
            if code == 38:
                fg = colour
            else:
                bg = colour
        i += 1
    return fg, bg, bold


def paint(text: str, fg, bg, bold) -> str:
    style = []
    if fg:
        style.append(f"color:{fg}")
    if bg:
        style.append(f"background:{bg}")
    if bold:
        style.append("font-weight:bold")
    body = escape(text)
    if not style or not body:
        return body
    return f'<span style="{";".join(style)}">{body}</span>'


def colourise(text: str, state: dict) -> str:
    out = []
    pos = 0
    for match in TOKEN.finditer(text):
        out.append(paint(text[pos:match.start()], state["fg"], state["bg"], state["bold"]))
        params = match.group(1) if match.group(1) is not None else match.group(2)
        state["fg"], state["bg"], state["bold"] = apply_sgr(
            params, state["fg"], state["bg"], state["bold"]
        )
        pos = match.end()
    out.append(paint(text[pos:], state["fg"], state["bg"], state["bold"]))
    return "".join(out)


def render_log() -> str:
    if not LOG.exists():
        return "(waiting for the game)"
    text = LOG.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()[-500:]
    state = {"fg": None, "bg": None, "bold": False}
    parts = []
    for line in lines:
        if line.startswith(">> "):
            parts.append(f'<span class="cmd">{escape(line)}</span>')
            state = {"fg": None, "bg": None, "bold": False}
        else:
            parts.append(colourise(line, state))
    body = "\n".join(parts)
    return body or "(waiting for the game)"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/events"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            last = None
            try:
                while True:
                    html = render_log()
                    if html != last:
                        payload = json.dumps(html)
                        self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                        self.wfile.flush()
                        last = html
                    time.sleep(0.2)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return
            return
        data = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        return


class DualServer(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    daemon_threads = True

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


if __name__ == "__main__":
    DualServer(("::", PORT), Handler).serve_forever()
