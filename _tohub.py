"""East to the Hubwards junction, northeast to Lobbin, then the Zephire shop."""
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
    steps = w.load()
    last = "southwest"
    for _ in range(28):
        low = here().lower()
        if "obvious exit" not in low:
            w.h.send("look")
            low = here().lower()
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
        elif "whilom" in low and "zephire" in low:
            order = ("west",)
        elif "whilom" in low:
            order = ("west", "northwest")
        elif "lobbin" in low and "whilom" in low:
            order = ("west", "northwest")
        elif "lobbin" in low:
            order = ("north", "northwest")
        elif "hubwards gate" in low or ("upper broadway" in low and "endless" in low):
            order = ("northeast",)
        else:
            order = ("east", "northeast")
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
        if "lobbin" in got.lower():
            print("ON lobbin", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
