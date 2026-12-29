"""Stay logged in. Append lines to cmds.txt; transcript goes to play-console.txt."""
import re
import socket
import time
from pathlib import Path

HOST = "discworld.starturtle.net"
PORT = 4242
ROOT = Path(__file__).resolve().parent
CMDS = ROOT / "cmds.txt"
OUT = ROOT / "play-console.txt"
ACCT = ROOT / "account.txt"
SEND_STOP = ROOT / "send.stop"
CMDS_SKIP = ROOT / "cmds.skip"

IAC, SE, SB = 255, 240, 250
WILL, WONT, DO, DONT = 251, 252, 253, 254
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*(?:\x07|\x1b\\)|\x1b.")


def strip_text(data: bytes) -> str:
    text = data.decode("latin-1", errors="replace")

    def keep_colour(match: re.Match) -> str:
        token = match.group(0)
        return token if token.endswith("m") else ""

    text = ANSI.sub(keep_colour, text).replace("\r", "").replace("\x00", "")
    return text


def ends_with_prompt(text: str) -> bool:
    plain = ANSI.sub("", text).replace("\r", "")
    for line in reversed(plain.splitlines()):
        if line.strip():
            return line.lstrip().startswith(">")
    return False


def load_password() -> str:
    for line in ACCT.read_text(encoding="utf-8").splitlines():
        if line.startswith("password: "):
            return line.split(": ", 1)[1]
    raise SystemExit("no password")


class Session:
    def __init__(self, password: str):
        self.password = password
        self.sock = socket.create_connection((HOST, PORT), timeout=20)
        self.sock.settimeout(0.05)
        self.closed = False
        self.out = OUT.open("a", encoding="utf-8")

    def close(self):
        self.closed = True
        try:
            self.sock.close()
        except OSError:
            pass
        try:
            self.out.close()
        except OSError:
            pass

    def _telnet(self, data: bytes) -> bytes:
        out = bytearray()
        replies = bytearray()
        i = 0
        n = len(data)
        while i < n:
            if data[i] != IAC:
                out.append(data[i])
                i += 1
                continue
            if i + 1 >= n:
                break
            cmd = data[i + 1]
            if cmd == IAC:
                out.append(IAC)
                i += 2
                continue
            if cmd in (WILL, WONT, DO, DONT):
                if i + 2 >= n:
                    break
                opt = data[i + 2]
                if cmd == DO:
                    replies += bytes([IAC, WONT, opt])
                elif cmd == WILL:
                    replies += bytes([IAC, DONT, opt])
                i += 3
                continue
            if cmd == SB:
                end = data.find(bytes([IAC, SE]), i + 2)
                if end < 0:
                    break
                i = end + 2
                continue
            i += 2
        if replies:
            self.sock.sendall(replies)
        return bytes(out)

    def read_for(self, seconds: float, quiet: float = 1.2, until_prompt: bool = False) -> str:
        end = time.time() + seconds
        last = time.time()
        chunks = []
        while time.time() < end:
            try:
                data = self.sock.recv(8192)
            except socket.timeout:
                if chunks and time.time() - last >= quiet:
                    if not until_prompt or ends_with_prompt("".join(chunks)):
                        break
                continue
            except OSError:
                self.closed = True
                chunks.append("\n[[EOF]]\n")
                self.write("\n[[EOF]]\n")
                break
            if not data:
                self.closed = True
                chunks.append("\n[[EOF]]\n")
                self.write("\n[[EOF]]\n")
                break
            text = strip_text(self._telnet(data))
            if text:
                if self.password:
                    text = text.replace(self.password, "********")
                chunks.append(text)
                self.write(text)
                last = time.time()
        return "".join(chunks)

    def write(self, text: str) -> None:
        self.out.write(text)
        self.out.flush()
        print(text, end="", flush=True)

    def send(self, line: str) -> None:
        self.sock.sendall((line + "\n").encode("latin-1", errors="replace"))
        shown = "********" if line == self.password else line
        self.write(f"\n>> {shown!r}\n")


def send_and_read(sess: Session, cmd: str, wait: float = 12) -> str:
    sess.send(cmd)
    got = sess.read_for(wait, quiet=0.2, until_prompt=True)
    for _ in range(20):
        low = got.lower()
        if "return to continue" in low or "press return" in low or "h for help" in low:
            sess.send("")
            got += sess.read_for(10, quiet=0.2, until_prompt=True)
            continue
        break
    return got


def wait_for_inventory_regen(sess: Session, seen: str, timeout: float = 45) -> str:
    """Read until Discworld finishes regenerating inventory after login."""
    text = seen
    deadline = time.time() + timeout
    while (
        "inventory regeneration complete" not in text.lower()
        and time.time() < deadline
        and not sess.closed
    ):
        text += sess.read_for(2.0, quiet=0.25)
    return text


def store_login_panels(sess: Session) -> None:
    """Run the stats alias once login has landed."""
    send_and_read(sess, "stats")


def main() -> None:
    password = load_password()
    if not OUT.exists():
        OUT.write_text("", encoding="utf-8")
    if not CMDS.exists():
        CMDS.write_text("", encoding="utf-8")
    # A restart must not replay commands already sitting in cmds.txt.
    offset = CMDS.stat().st_size
    sess = Session(password)
    try:
        banner = sess.read_for(12, quiet=1.0)
        if "Your choice:" not in banner:
            banner += sess.read_for(8, quiet=1.0)
        sess.send("Barleyfold")
        blob = sess.read_for(12, quiet=1.0)
        if "password" in blob.lower():
            sess.send(password)
            blob = sess.read_for(12, quiet=1.0)
        if "throw the other copy out" in blob.lower():
            sess.send("y")
            blob = sess.read_for(15, quiet=1.4)
        # Wait until the room or a prompt we must answer.
        if "obvious exits" not in blob.lower():
            blob += sess.read_for(20, quiet=1.6)
        if "obvious exits" in blob.lower():
            wait_for_inventory_regen(sess, blob)
            store_login_panels(sess)
        idle = time.time() + 600
        while time.time() < idle and not sess.closed:
            if not CMDS.exists():
                time.sleep(0.05)
                continue
            # Read only commands added since the last check. The queue is
            # already about a megabyte, and a full reread delayed every send.
            size = CMDS.stat().st_size
            if offset > size:
                offset = size
            if size == offset:
                fresh = ""
            else:
                with CMDS.open("rb") as handle:
                    handle.seek(offset)
                    fresh = handle.read().decode("utf-8", errors="replace")
                    offset = handle.tell()
            # Emergency stop clears the unsent command queue and sends nothing.
            if SEND_STOP.exists() or CMDS_SKIP.exists():
                offset = CMDS.stat().st_size
                try:
                    CMDS_SKIP.unlink()
                except FileNotFoundError:
                    pass
                extra = sess.read_for(0.05, quiet=0.05)
                if extra.strip():
                    idle = time.time() + 600
                continue
            if not fresh.strip():
                extra = sess.read_for(0.05, quiet=0.05)
                if extra.strip():
                    idle = time.time() + 600
                    low = extra.lower()
                    # stats and skills can page after the short command read ends.
                    if (
                        "return to continue" in low
                        or "press return" in low
                        or "h for help" in low
                    ):
                        sess.send("")
                        sess.read_for(10, quiet=0.2, until_prompt=True)
                continue
            for raw in fresh.splitlines():
                if SEND_STOP.exists():
                    break
                cmd = raw.strip("\n")
                if cmd == "[[BLANK]]":
                    sess.send("")
                    sess.read_for(12, quiet=0.2, until_prompt=True)
                    idle = time.time() + 600
                    continue
                if cmd == "":
                    continue
                if cmd == "[[QUITSESSION]]":
                    return
                sess.send(cmd)
                wait = 4 if cmd in ("quit", "south", "north", "east", "west", "northeast", "northwest", "southeast", "southwest", "up", "down") else 2
                got = sess.read_for(wait, quiet=0.12, until_prompt=True)
                idle = time.time() + 600
                if "[[EOF]]" in got:
                    return
                # Pager: one blank line.
                low = got.lower()
                if (
                    "return to continue" in low
                    or "press return" in low
                    or "h for help" in low
                ):
                    sess.send("")
                    sess.read_for(10, quiet=0.2, until_prompt=True)
    finally:
        sess.close()


if __name__ == "__main__":
    main()
