"""Southwest on Endless from the Hubwards junction to the Zephire shop."""
import _circhunt
import _wayhunt as w


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah", "dnoces"))


def main() -> None:
    w.h.send("look")
    steps = w.load()
    last = "southeast"
    for _ in range(20):
        body = here()
        low = body.lower()
        if "obvious exit" not in low:
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(here())
        low = here().lower()
        if shop(low) and "south" in found:
            w.h.send("south")
            _circhunt.sell_loot()
            print("SOLD", flush=True)
            print("HIT zephire store")
            return
        if "zephire" in low and "whilom" in low:
            order = ("north", "northwest")
        elif "whilom" in low:
            order = ("west", "northwest")
        elif "lobbin" in low:
            order = ("northwest", "north", "west")
        else:
            order = ("southwest", "south")
        back = w.h.BACK.get(last, "")
        choice = next((d for d in order if d in found and d != back), "")
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "zephire" in got.lower() and "whilom" in got.lower():
            print("ON zephire", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
