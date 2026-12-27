"""Guild slashes on the current sailor. No movement."""
import time
import hunt_loop as h

ID = "sailor"


def latest_gp(text: str) -> int | None:
    hits = list(h.re.finditer(r"gp:\s*(\d+)", text.lower()))
    if not hits:
        return None
    return int(hits[-1].group(1))


def main() -> None:
    mark = len(h.console())
    while True:
        text = h.console()
        chunk = text[mark:]
        low = chunk.lower()
        if "you kill" in low or "you stop hunting" in low or "your feet run away" in low:
            h.status("fight over")
            return
        if "not fighting" in low and "slash" in low:
            h.status("not fighting")
            return
        gp = latest_gp(text[-4000:])
        if gp is None or gp < 64:
            time.sleep(0.4)
            continue
        result = h.send(f"slash {ID} with short sword", timeout=12).lower()
        if "can't muster" in result or "cannot muster" in result or "not fighting" in result:
            h.status("stop specials")
            time.sleep(2)
        if "you kill" in result:
            h.status("killed")
            return


if __name__ == "__main__":
    main()
