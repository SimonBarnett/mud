"""Keep fixing the helm and hauberk until they are finished or GP runs out."""
import hunt_loop as h


def last(cmd: str) -> str:
    chunk = h.plain(h.send(cmd, timeout=25))
    line = " ".join(chunk.split())
    at = line.lower().rfind(">> ")
    text = line[at:] if at >= 0 else line[-300:]
    print(text[:320], flush=True)
    return text.lower()


def fix_one(name: str) -> None:
    for _ in range(6):
        low = last(f"remove {name}")
        if "you remove" not in low and "already" not in low:
            return
        low = last(f"fix {name}")
        last(f"wear {name}")
        if "top condition" in low or "completely" in low:
            return
        if "too tired" in low or "cannot" in low or "can't" in low:
            return


def main() -> None:
    fix_one("helm")
    fix_one("hauberk")


if __name__ == "__main__":
    main()
